from datetime import datetime, timedelta
from django.utils import timezone
from .models import IrrigationSchedule
from weather.models import WeatherData
import requests
from django.conf import settings

def check_rain_and_control_irrigation():
    """
    Check current rain status and control irrigation automatically
    This function should be called every hour
    """
    from users.models import CustomUser
    
    results = []
    
    # Check for all users
    for user in CustomUser.objects.filter(is_active=True):
        if not user.location:
            continue
        
        try:
            # Fetch current weather
            api_key = settings.OPENWEATHER_API_KEY
            url = f"http://api.openweathermap.org/data/2.5/weather?q={user.location}&appid={api_key}&units=metric"
            response = requests.get(url)
            data = response.json()
            
            if response.status_code == 200:
                # Check if it's currently raining
                is_raining = False
                rain_prob = 0
                
                weather_main = data['weather'][0]['main'].lower()
                if 'rain' in weather_main or 'drizzle' in weather_main:
                    is_raining = True
                    rain_prob = 100
                elif 'rain' in data:
                    is_raining = True
                    rain_prob = 80
                else:
                    # Check rain probability from forecast
                    if 'rain' in data:
                        rain_prob = min(data['rain'].get('1h', 0) * 10, 100)
                    elif 'clouds' in data:
                        # Rough estimate based on cloud cover
                        rain_prob = data['clouds'].get('all', 0) * 0.5
                
                # Get paused schedules for this user
                paused_schedules = IrrigationSchedule.objects.filter(
                    user=user,
                    is_paused_for_rain=True,
                    is_completed=False
                )
                
                current_time = timezone.now()
                
                if is_raining or rain_prob > 60:
                    # PAUSE all upcoming schedules in next 12 hours
                    upcoming_schedules = IrrigationSchedule.objects.filter(
                        user=user,
                        is_completed=False,
                        is_paused_for_rain=False,
                        scheduled_time__lte=current_time + timedelta(hours=12)
                    )
                    
                    rain_until = current_time + timedelta(hours=6)  # Expect rain for 6 hours
                    
                    for schedule in upcoming_schedules:
                        schedule.is_paused_for_rain = True
                        schedule.rain_expected_until = rain_until
                        schedule.status = 'paused'
                        schedule.notes = f"⏸️ PAUSED - Rain detected ({rain_prob:.0f}% probability)"
                        schedule.auto_resume_after_rain_check = True
                        schedule.save()
                    
                    results.append(f"User {user.username}: {upcoming_schedules.count()} schedules paused due to rain")
                
                else:
                    # NO RAIN - Resume paused schedules if rain window has passed
                    for schedule in paused_schedules:
                        if schedule.rain_expected_until and schedule.rain_expected_until < current_time:
                            # Rain window passed, no rain occurred
                            schedule.is_paused_for_rain = False
                            schedule.rain_expected_until = None
                            schedule.status = 'resumed'
                            schedule.notes = f"▶️ RESUMED - No rain occurred, auto-resuming irrigation"
                            schedule.save()
                            
                            results.append(f"User {user.username}: Schedule for {schedule.crop.name} resumed")
        
        except Exception as e:
            results.append(f"Error for user {user.username}: {str(e)}")
    
    return results


def get_rain_status(user):
    """
    Get current rain monitoring status for a user
    """
    try:
        api_key = settings.OPENWEATHER_API_KEY
        url = f"http://api.openweathermap.org/data/2.5/weather?q={user.location}&appid={api_key}&units=metric"
        response = requests.get(url)
        data = response.json()
        
        if response.status_code == 200:
            weather_main = data['weather'][0]['main'].lower()
            is_raining = 'rain' in weather_main or 'drizzle' in weather_main
            
            paused_count = IrrigationSchedule.objects.filter(
                user=user,
                is_paused_for_rain=True,
                is_completed=False
            ).count()
            
            return {
                'is_raining': is_raining,
                'weather': data['weather'][0]['description'],
                'paused_schedules': paused_count,
                'current_temp': data['main']['temp'],
            }
    
    except Exception:
        pass
    
    return None