from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import datetime
from .models import IrrigationSchedule
from .rain_monitor import check_rain_and_control_irrigation
from crops.models import Crop

@login_required
def schedule_list(request):
    schedules = IrrigationSchedule.objects.filter(user=request.user).order_by('-scheduled_time')
    
    # Get user's crops for manual schedule creation
    user_crops = Crop.objects.filter(user=request.user, is_active=True)
    
    context = {
        'schedules': schedules,
        'user_crops': user_crops,  # For manual schedule form
    }
    
    return render(request, 'irrigation/schedule_list.html', context)

@login_required
def cancel_schedule(request, schedule_id):
    schedule = get_object_or_404(IrrigationSchedule, id=schedule_id, user=request.user)
    crop_name = schedule.crop.name
    schedule.delete()
    messages.success(request, f'Irrigation schedule for {crop_name} cancelled.')
    return redirect('irrigation:schedule_list')

@login_required
def complete_schedule(request, schedule_id):
    """
    Manually mark irrigation as completed
    ✅ Prevents completing future schedules
    """
    schedule = get_object_or_404(IrrigationSchedule, id=schedule_id, user=request.user)
    
    # ✅ VALIDATION: Can't complete a future schedule
    current_time = timezone.now()
    if schedule.scheduled_time > current_time:
        messages.error(request, f'⚠️ Cannot complete a future schedule! This irrigation is scheduled for {schedule.scheduled_time.strftime("%d %b, %I:%M %p")}.')
        return redirect('irrigation:schedule_list')
    
    if not schedule.is_completed:
        schedule.is_completed = True
        schedule.status = 'manual'
        schedule.notes = f"✓ Manually completed on {current_time.strftime('%d %b, %I:%M %p')}"
        schedule.save()
        messages.success(request, f'✓ Irrigation for {schedule.crop.name} marked as completed!')
    else:
        messages.info(request, 'This schedule was already completed.')
    
    return redirect('irrigation:schedule_list')

@login_required
def create_manual_schedule(request):
    """
    ✅ NEW: Create manual irrigation schedule with past-time validation
    """
    if request.method == 'POST':
        crop_id = request.POST.get('crop_id')
        scheduled_date = request.POST.get('scheduled_date')
        scheduled_time = request.POST.get('scheduled_time')
        water_amount = request.POST.get('water_amount')
        notes = request.POST.get('notes', 'Manual schedule')
        
        try:
            # Get crop
            crop = Crop.objects.get(id=crop_id, user=request.user, is_active=True)
            
            # ✅ CRITICAL VALIDATION: Combine date and time, then check if it's in the past
            scheduled_datetime_str = f"{scheduled_date} {scheduled_time}"
            scheduled_datetime = timezone.make_aware(
                datetime.strptime(scheduled_datetime_str, '%Y-%m-%d %H:%M')
            )
            current_time = timezone.now()
            
            if scheduled_datetime <= current_time:
                messages.error(request, '⚠️ Cannot schedule irrigation in the past! Please select a future date and time.')
                return redirect('irrigation:schedule_list')
            
            # Create schedule
            IrrigationSchedule.objects.create(
                user=request.user,
                crop=crop,
                scheduled_time=scheduled_datetime,
                water_amount=float(water_amount),
                status='manual',
                is_completed=False,
                notes=notes
            )
            
            messages.success(request, f'✓ Manual irrigation schedule created for {crop.name} at {scheduled_datetime.strftime("%d %b, %I:%M %p")}')
            
        except Crop.DoesNotExist:
            messages.error(request, '⚠️ Invalid crop selected.')
        except ValueError:
            messages.error(request, '⚠️ Invalid date/time format or water amount.')
        except Exception as e:
            messages.error(request, f'⚠️ Error creating schedule: {str(e)}')
        
        return redirect('irrigation:schedule_list')
    
    # If GET request, redirect to schedule list
    return redirect('irrigation:schedule_list')

@login_required
def check_rain_now(request):
    """
    Manual trigger to check rain and control irrigation
    """
    results = check_rain_and_control_irrigation()
    
    if results:
        for result in results:
            if 'Error' in result:
                messages.error(request, result)
            else:
                messages.success(request, result)
    else:
        messages.info(request, 'Rain check completed. No changes needed.')
    
    return redirect('irrigation:schedule_list')