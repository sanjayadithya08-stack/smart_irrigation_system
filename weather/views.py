from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from .models import WeatherData
import requests

@login_required
def fetch_weather(request):
    # Check if user has location
    if not request.user.location:
        messages.error(request, 'Please update your location in your profile first!')
        return redirect('users:dashboard')
    
    try:
        # Call OpenWeatherMap API
        api_key = settings.OPENWEATHER_API_KEY
        location = request.user.location
        url = f"http://api.openweathermap.org/data/2.5/weather?q={location}&appid={api_key}&units=metric"
        
        response = requests.get(url)
        data = response.json()
        
        if response.status_code == 200:
            # Extract weather data
            temperature = data['main']['temp']
            humidity = data['main']['humidity']
            weather_desc = data['weather'][0]['description']
            
            # Calculate rain probability (if rain data exists)
            rain_prob = 0
            if 'rain' in data:
                rain_prob = min(data['rain'].get('1h', 0) * 10, 100)  # Convert to percentage
            elif 'rain' in weather_desc.lower():
                rain_prob = 70
            
            # Save to database
            WeatherData.objects.create(
                user=request.user,
                location=location,
                temperature=temperature,
                humidity=humidity,
                rain_probability=rain_prob,
                weather_description=weather_desc.title()
            )
            
            messages.success(request, f'Weather data fetched successfully! {weather_desc.title()}')
        else:
            messages.error(request, f'Could not fetch weather for {location}. Please check location name.')
    
    except Exception as e:
        messages.error(request, f'Error fetching weather: {str(e)}')
    
    return redirect('users:dashboard')


@login_required
def weather_forecast(request):
    """
    Display 7-day weather forecast with radar
    """
    if not request.user.location:
        messages.error(request, 'Please update your location in your profile first!')
        return redirect('users:dashboard')
    
    try:
        api_key = settings.OPENWEATHER_API_KEY
        location = request.user.location
        
        # Get coordinates first
        geo_url = f"http://api.openweathermap.org/geo/1.0/direct?q={location}&limit=1&appid={api_key}"
        geo_response = requests.get(geo_url)
        geo_data = geo_response.json()
        
        if geo_data and len(geo_data) > 0:
            lat = geo_data[0]['lat']
            lon = geo_data[0]['lon']
            
            # Get 7-day forecast
            forecast_url = f"http://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&appid={api_key}&units=metric"
            forecast_response = requests.get(forecast_url)
            forecast_data = forecast_response.json()
            
            # Process forecast data
            daily_forecasts = {}
            
            for item in forecast_data.get('list', [])[:40]:
                date = item['dt_txt'].split(' ')[0]
                
                if date not in daily_forecasts:
                    daily_forecasts[date] = {
                        'date': date,
                        'temps': [],
                        'humidity': [],
                        'rain_prob': 0,
                        'description': item['weather'][0]['description'],
                        'icon': item['weather'][0]['icon']
                    }
                
                daily_forecasts[date]['temps'].append(item['main']['temp'])
                daily_forecasts[date]['humidity'].append(item['main']['humidity'])
                
                if 'rain' in item:
                    daily_forecasts[date]['rain_prob'] = max(
                        daily_forecasts[date]['rain_prob'],
                        min(item['rain'].get('3h', 0) * 10, 100)
                    )
                elif 'rain' in item['weather'][0]['description'].lower():
                    daily_forecasts[date]['rain_prob'] = max(daily_forecasts[date]['rain_prob'], 60)
            
            # Calculate daily averages
            forecast_list = []
            for date, data in list(daily_forecasts.items())[:7]:
                forecast_list.append({
                    'date': date,
                    'temp_min': min(data['temps']),
                    'temp_max': max(data['temps']),
                    'temp_avg': sum(data['temps']) / len(data['temps']),
                    'humidity': sum(data['humidity']) / len(data['humidity']),
                    'rain_prob': data['rain_prob'],
                    'description': data['description'].title(),
                    'icon': data['icon']
                })
            
            context = {
                'forecasts': forecast_list,
                'location': location,
                'lat': lat,
                'lon': lon,
                'api_key': api_key  # For radar map
            }
            
            return render(request, 'weather/forecast.html', context)
        
        else:
            messages.error(request, 'Could not find location coordinates.')
            return redirect('users:dashboard')
    
    except Exception as e:
        messages.error(request, f'Error fetching forecast: {str(e)}')
        return redirect('users:dashboard')