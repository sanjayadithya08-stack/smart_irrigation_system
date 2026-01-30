from datetime import datetime, timedelta
from django.utils import timezone
from .models import IrrigationSchedule
from crops.models import Crop
from weather.models import WeatherData

def create_irrigation_schedules(crop_id):
    """
    Automatically create irrigation schedules for a crop
    Skips days with high rain probability
    Doubles frequency for day after rain
    ✅ Only creates schedules for future times (no past scheduling)
    """
    try:
        crop = Crop.objects.get(id=crop_id)
        
        # ✅ Validate crop planting date is not in the past
        current_time = timezone.now()
        if crop.planting_date and crop.planting_date < current_time.date():
            # If planting date is in past, we still process but start from today
            pass
        
        # Delete old pending schedules for this crop
        IrrigationSchedule.objects.filter(
            crop=crop,
            is_completed=False
        ).delete()
        
        # Get latest weather data
        latest_weather = WeatherData.objects.filter(user=crop.user).first()
        
        # Create schedules for next 7 days
        times_per_day = crop.irrigation_frequency
        hours_between = 24 // times_per_day
        
        previous_day_was_rainy = False
        
        for day in range(7):
            schedule_date = current_time + timedelta(days=day)
            
            # Simulate rain probability for future days
            if latest_weather:
                estimated_rain_prob = max(0, latest_weather.rain_probability - (day * 10))
            else:
                estimated_rain_prob = 0
            
            # Decision logic
            if estimated_rain_prob > 60:
                # HIGH RAIN - Skip irrigation this day
                schedule_time = schedule_date.replace(hour=8, minute=0, second=0, microsecond=0)
                
                # ✅ Only create if time is in future
                if schedule_time > current_time:
                    IrrigationSchedule.objects.create(
                        user=crop.user,
                        crop=crop,
                        scheduled_time=schedule_time,
                        water_amount=0,
                        status='auto',
                        is_completed=False,
                        notes=f"⚠️ CANCELLED - High rain probability ({estimated_rain_prob:.0f}%)"
                    )
                previous_day_was_rainy = True
            else:
                # Determine frequency for today
                if previous_day_was_rainy and day > 0:
                    today_frequency = times_per_day * 2
                    water_per_session = crop.water_requirement / today_frequency
                    note = f"💧 DOUBLED - Compensating for yesterday's rain"
                else:
                    today_frequency = times_per_day
                    water_per_session = crop.water_requirement / times_per_day
                    note = "✓ Normal schedule"
                
                # Create schedules for this day
                hours_between_today = 24 // today_frequency
                
                for session in range(today_frequency):
                    schedule_time = schedule_date.replace(hour=6, minute=0, second=0, microsecond=0) + timedelta(
                        hours=(session * hours_between_today)
                    )
                    
                    # ✅ CRITICAL: Only create schedules for future times
                    if schedule_time > current_time:
                        IrrigationSchedule.objects.create(
                            user=crop.user,
                            crop=crop,
                            scheduled_time=schedule_time,
                            water_amount=water_per_session,
                            status='auto',
                            is_completed=False,
                            notes=note
                        )
                
                previous_day_was_rainy = False
        
        return f"Created smart irrigation schedules for {crop.name}"
    
    except Crop.DoesNotExist:
        return "Crop not found"
    except Exception as e:
        return f"Error: {str(e)}"