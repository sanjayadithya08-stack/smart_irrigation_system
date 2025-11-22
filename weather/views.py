from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import WeatherData
import random

@login_required
def fetch_weather(request):
    # Simulated weather data (you'll integrate real API later)
    weather_data = WeatherData.objects.create(
        user=request.user,
        location=request.user.location,
        temperature=random.uniform(20, 35),
        humidity=random.uniform(40, 90),
        rain_probability=random.uniform(0, 100),
        weather_description='Partly Cloudy'
    )
    
    messages.success(request, 'Weather data fetched successfully!')
    return redirect('users:dashboard')