from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import CustomUser
from crops.models import Crop
from irrigation.models import IrrigationSchedule
from weather.models import WeatherData

def home(request):
    if request.user.is_authenticated:
        return redirect('users:dashboard')
    return render(request, 'users/home.html')

def signup(request):
    from .location_mapper import get_soil_type_from_location
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        phone_number = request.POST.get('phone_number')
        location = request.POST.get('location')
        
        if CustomUser.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists!')
            return redirect('users:signup')
        
        # Auto-detect soil type if not provided
        manual_soil = request.POST.get('soil_type')
        if manual_soil and manual_soil != '':
            soil_type = manual_soil
        else:
            soil_type = get_soil_type_from_location(location)
        
        user = CustomUser.objects.create_user(
            username=username,
            email=email,
            password=password,
            phone_number=phone_number,
            location=location,
            soil_type=soil_type
        )
        
        messages.success(request, f'Account created successfully! Soil type detected: {soil_type}.')
        return redirect('users:login')
    
    return render(request, 'users/signup.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            return redirect('users:dashboard')
        else:
            messages.error(request, 'Invalid username or password!')
    
    return render(request, 'users/login.html')

def logout_view(request):
    logout(request)
    messages.success(request, 'Logged out successfully!')
    return redirect('users:home')

from .notifications import check_rain_alerts, get_irrigation_recommendations
@login_required
def dashboard(request):
    # Get user's crops
    crops = Crop.objects.filter(user=request.user, is_active=True)
    
    # Get upcoming irrigation schedules
    upcoming_schedules = IrrigationSchedule.objects.filter(
        user=request.user,
        is_completed=False
    ).order_by('scheduled_time')[:5]
    
    # Get latest weather data
    latest_weather = WeatherData.objects.filter(user=request.user).first()
    
    # Analytics data
    from django.db.models import Sum, Count
    from datetime import timedelta
    from django.utils import timezone
    
    # Total water usage (completed schedules)
    total_water_used = IrrigationSchedule.objects.filter(
        user=request.user,
        is_completed=True
    ).aggregate(total=Sum('water_amount'))['total'] or 0
    
    # Water usage by crop
    water_by_crop = []
    for crop in crops:
        water = IrrigationSchedule.objects.filter(
            crop=crop,
            is_completed=True
        ).aggregate(total=Sum('water_amount'))['total'] or 0
        water_by_crop.append({
            'name': crop.name,
            'water': float(water)
        })
    
    # Weekly water usage (last 7 days)
    weekly_data = []
    for i in range(7):
        date = timezone.now() - timedelta(days=6-i)
        day_water = IrrigationSchedule.objects.filter(
            user=request.user,
            is_completed=True,
            scheduled_time__date=date.date()
        ).aggregate(total=Sum('water_amount'))['total'] or 0
        weekly_data.append({
            'date': date.strftime('%m/%d'),
            'water': float(day_water)
        })
    
    # Crop growth distribution
    growth_stages = crops.values('growth_stage').annotate(count=Count('id'))
    
    context = {
    'crops': crops,
    'schedules': upcoming_schedules,
    'weather': latest_weather,
    'total_water_used': total_water_used,
    'water_by_crop': water_by_crop,
    'weekly_data': weekly_data,
    'growth_stages': growth_stages,
    'rain_alerts': check_rain_alerts(request.user),  # Add this
    'recommendations': get_irrigation_recommendations(request.user),  # Add this
    }
    
    return render(request, 'users/dashboard.html', context)
    
    return render(request, 'users/dashboard.html', context)
@login_required
def profile(request):
    if request.method == 'POST':
        user = request.user
        user.location = request.POST.get('location')
        user.phone_number = request.POST.get('phone_number')
        user.soil_type = request.POST.get('soil_type')
        user.save()
        
        
        messages.success(request, 'Profile updated successfully!')
        return redirect('users:dashboard')
    
    return render(request, 'users/profile.html')