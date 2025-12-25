from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import IrrigationSchedule
from .rain_monitor import check_rain_and_control_irrigation

@login_required
def schedule_list(request):
    schedules = IrrigationSchedule.objects.filter(user=request.user).order_by('-scheduled_time')
    
    context = {
        'schedules': schedules,
    }
    
    return render(request, 'irrigation/schedule_list.html', context)

@login_required
def cancel_schedule(request, schedule_id):
    schedule = get_object_or_404(IrrigationSchedule, id=schedule_id, user=request.user)
    schedule.delete()
    messages.success(request, f'Irrigation schedule for {schedule.crop.name} cancelled.')
    return redirect('users:dashboard')

@login_required
def check_rain_now(request):
    """
    Manual trigger to check rain and control irrigation
    """
    from .rain_monitor import check_rain_and_control_irrigation
    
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