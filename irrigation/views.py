from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import IrrigationSchedule

@login_required
def schedule_list(request):
    schedules = IrrigationSchedule.objects.filter(user=request.user).order_by('-scheduled_time')
    
    context = {
        'schedules': schedules,
    }
    
    return render(request, 'irrigation/schedule_list.html', context)