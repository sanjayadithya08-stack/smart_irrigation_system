from weather.models import WeatherData
from irrigation.models import IrrigationSchedule
from django.utils import timezone
from datetime import timedelta

def check_rain_alerts(user):
    """
    Check weather and return rain alerts if needed
    """
    alerts = []
    
    # Get latest weather
    latest_weather = WeatherData.objects.filter(user=user).first()
    
    if not latest_weather:
        return alerts
    
    rain_prob = latest_weather.rain_probability
    
    # High rain alert
    if rain_prob > 60:
        # Get upcoming schedules in next 24 hours
        tomorrow = timezone.now() + timedelta(hours=24)
        upcoming = IrrigationSchedule.objects.filter(
            user=user,
            is_completed=False,
            scheduled_time__lte=tomorrow
        ).count()
        
        alerts.append({
            'type': 'danger',
            'icon': '🌧️',
            'title': 'Heavy Rain Expected!',
            'message': f'{rain_prob:.0f}% chance of rain. Consider canceling {upcoming} upcoming irrigation schedules to save water.',
            'action': 'View Schedules'
        })
    
    # Moderate rain info
    elif rain_prob > 30:
        alerts.append({
            'type': 'warning',
            'icon': '☁️',
            'title': 'Rain Possible',
            'message': f'{rain_prob:.0f}% chance of rain. Monitor weather closely.',
            'action': None
        })
    
    # Perfect weather
    elif rain_prob < 10 and latest_weather.temperature > 20:
        alerts.append({
            'type': 'success',
            'icon': '☀️',
            'title': 'Perfect Farming Weather!',
            'message': f'Clear skies, {latest_weather.temperature:.1f}°C. Great day for field work!',
            'action': None
        })
    
    return alerts


def get_irrigation_recommendations(user):
    """
    Get smart irrigation recommendations based on weather
    """
    recommendations = []
    
    latest_weather = WeatherData.objects.filter(user=user).first()
    
    if not latest_weather:
        return recommendations
    
    # High humidity - reduce watering
    if latest_weather.humidity > 80:
        recommendations.append({
            'type': 'info',
            'icon': '💧',
            'message': f'High humidity ({latest_weather.humidity:.0f}%). Consider reducing water amounts by 20%.'
        })
    
    # Low humidity - increase watering
    if latest_weather.humidity < 40:
        recommendations.append({
            'type': 'warning',
            'icon': '🔥',
            'message': f'Low humidity ({latest_weather.humidity:.0f}%). Crops may need extra water.'
        })
    
    # High temperature
    if latest_weather.temperature > 35:
        recommendations.append({
            'type': 'danger',
            'icon': '🌡️',
            'message': f'Very hot ({latest_weather.temperature:.1f}°C)! Increase irrigation frequency and water early morning/evening.'
        })
    
    return recommendations