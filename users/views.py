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
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        phone_number = request.POST.get('phone_number')
        location = request.POST.get('location')
        
        if CustomUser.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists!')
            return redirect('users:signup')
        
        user = CustomUser.objects.create_user(
            username=username,
            email=email,
            password=password,
            phone_number=phone_number,
            location=location
        )
        
        messages.success(request, 'Account created successfully! Please login.')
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
    
    context = {
        'crops': crops,
        'schedules': upcoming_schedules,
        'weather': latest_weather,
    }
    
    return render(request, 'users/dashboard.html', context)