from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Crop
from weather.models import WeatherData
from datetime import datetime, timedelta

# Water requirement mapping (liters per day)
WATER_REQUIREMENTS = {
    'very high': 15.0,
    'high': 10.0,
    'medium': 5.0,
    'low': 3.0,
}

# Frequency mapping (times per day)
FREQUENCY_MAP = {
    'very high': 3,
    'high': 2,
    'medium': 2,
    'low': 1,
}

@login_required
def crop_suggestion(request):
    # Get latest weather data
    latest_weather = WeatherData.objects.filter(user=request.user).first()
    
    # Get current season
    month = datetime.now().month
    if month in [12, 1, 2]:
        season = 'winter'
    elif month in [3, 4, 5]:
        season = 'summer'
    elif month in [6, 7, 8, 9]:
        season = 'monsoon'
    else:
        season = 'autumn'
    
    # Advanced crop recommendation logic
    user_soil = request.user.soil_type.lower() if request.user.soil_type else 'loamy'
    
    # Comprehensive crop database with requirements
    crop_database = {
        'Rice': {
            'soil': ['loamy', 'clay', 'silt'],
            'season': ['monsoon', 'summer'],
            'temp_range': (20, 35),
            'water_need': 'high',
            'humidity': 'high',
            'duration': 120
        },
        'Wheat': {
            'soil': ['loamy', 'clay', 'silt'],
            'season': ['winter', 'autumn'],
            'temp_range': (12, 25),
            'water_need': 'medium',
            'humidity': 'medium',
            'duration': 110
        },
        'Corn': {
            'soil': ['loamy', 'sandy'],
            'season': ['summer', 'monsoon'],
            'temp_range': (18, 32),
            'water_need': 'medium',
            'humidity': 'medium',
            'duration': 90
        },
        'Tomato': {
            'soil': ['loamy', 'sandy'],
            'season': ['summer', 'winter'],
            'temp_range': (18, 27),
            'water_need': 'medium',
            'humidity': 'low',
            'duration': 75
        },
        'Potato': {
            'soil': ['sandy', 'loamy'],
            'season': ['winter', 'autumn'],
            'temp_range': (15, 25),
            'water_need': 'medium',
            'humidity': 'medium',
            'duration': 90
        },
        'Cotton': {
            'soil': ['loamy', 'clay'],
            'season': ['summer', 'monsoon'],
            'temp_range': (21, 35),
            'water_need': 'medium',
            'humidity': 'low',
            'duration': 150
        },
        'Sugarcane': {
            'soil': ['loamy', 'clay'],
            'season': ['monsoon', 'summer'],
            'temp_range': (20, 35),
            'water_need': 'very high',
            'humidity': 'high',
            'duration': 365
        },
        'Cabbage': {
            'soil': ['loamy', 'silt'],
            'season': ['winter', 'autumn'],
            'temp_range': (15, 20),
            'water_need': 'medium',
            'humidity': 'medium',
            'duration': 70
        },
        'Carrot': {
            'soil': ['sandy', 'loamy'],
            'season': ['winter', 'autumn'],
            'temp_range': (15, 20),
            'water_need': 'low',
            'humidity': 'low',
            'duration': 80
        },
        'Onion': {
            'soil': ['loamy', 'sandy'],
            'season': ['winter', 'summer'],
            'temp_range': (13, 24),
            'water_need': 'medium',
            'humidity': 'low',
            'duration': 100
        }
    }
    
    # Score each crop based on conditions
    crop_scores = {}
    current_temp = latest_weather.temperature if latest_weather else 25
    current_humidity = latest_weather.humidity if latest_weather else 60
    
    for crop_name, requirements in crop_database.items():
        score = 0
        reasons = []
        
        # Soil compatibility (40 points)
        if user_soil in requirements['soil']:
            score += 40
            reasons.append(f"Perfect soil match ({user_soil})")
        elif user_soil:
            score += 10
            reasons.append(f"Can grow in {user_soil} soil")
        
        # Season compatibility (30 points)
        if season in requirements['season']:
            score += 30
            reasons.append(f"Ideal for {season} season")
        else:
            score += 10
            reasons.append(f"Can be grown off-season")
        
        # Temperature compatibility (20 points)
        temp_min, temp_max = requirements['temp_range']
        if temp_min <= current_temp <= temp_max:
            score += 20
            reasons.append(f"Perfect temperature range")
        elif temp_min - 5 <= current_temp <= temp_max + 5:
            score += 10
            reasons.append(f"Acceptable temperature")
        
        # Humidity compatibility (10 points)
        if requirements['humidity'] == 'high' and current_humidity > 70:
            score += 10
            reasons.append("High humidity suitable")
        elif requirements['humidity'] == 'medium' and 40 <= current_humidity <= 70:
            score += 10
            reasons.append("Moderate humidity suitable")
        elif requirements['humidity'] == 'low' and current_humidity < 40:
            score += 10
            reasons.append("Low humidity suitable")
        else:
            score += 5
        
        crop_scores[crop_name] = {
            'score': score,
            'reasons': reasons,
            'water_need': requirements['water_need'],
            'duration': requirements['duration']
        }
    
    # Sort crops by score
    recommended_crops = sorted(crop_scores.items(), key=lambda x: x[1]['score'], reverse=True)[:6]
    
    context = {
        'recommended_crops': recommended_crops,
        'soil_type': user_soil,
        'season': season,
        'weather': latest_weather,
        'current_temp': current_temp,
    }
    
    return render(request, 'crops/suggestion.html', context)


@login_required
def add_crop(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        planting_date = request.POST.get('planting_date')
        soil_type = request.POST.get('soil_type')
        water_requirement = float(request.POST.get('water_requirement'))
        irrigation_frequency = int(request.POST.get('irrigation_frequency'))
        
        # ✅ BACKEND VALIDATION - Prevent past planting dates
        planting_date_obj = datetime.strptime(planting_date, '%Y-%m-%d').date()
        today = timezone.now().date()
        
        if planting_date_obj < today:
            messages.error(request, '⚠️ Cannot plant crops in the past! Please select today or a future date.')
            # Re-render form with previous data
            context = {
                'suggested_crop': name,
                'recommended_water': water_requirement,
                'recommended_frequency': irrigation_frequency,
                'duration': 90,
            }
            return render(request, 'crops/add_crop.html', context)
        
        # Calculate harvest date (assume 90 days growth period)
        harvest_date = planting_date_obj + timedelta(days=90)
        
        crop = Crop.objects.create(
            user=request.user,
            name=name,
            planting_date=planting_date_obj,
            expected_harvest_date=harvest_date,
            soil_type=soil_type,
            water_requirement=water_requirement,
            irrigation_frequency=irrigation_frequency
        )
        
        # Automatically create irrigation schedules
        from irrigation.scheduler import create_irrigation_schedules
        create_irrigation_schedules(crop.id)
        
        messages.success(request, f'{name} added successfully! Automatic irrigation schedules created for next 7 days.')
        return redirect('users:dashboard')
    
    # Get pre-filled data from URL parameters
    suggested_crop = request.GET.get('crop', '')
    water_need = request.GET.get('water', 'medium')
    duration = request.GET.get('duration', '90')
    
    # Calculate recommended values
    recommended_water = WATER_REQUIREMENTS.get(water_need, 5.0)
    recommended_frequency = FREQUENCY_MAP.get(water_need, 2)
    
    context = {
        'suggested_crop': suggested_crop,
        'recommended_water': recommended_water,
        'recommended_frequency': recommended_frequency,
        'duration': duration,
    }
    
    return render(request, 'crops/add_crop.html', context)

@login_required
def update_growth_stage(request, crop_id):
    if request.method == 'POST':
        try:
            crop = Crop.objects.get(id=crop_id, user=request.user)
            new_stage = request.POST.get('growth_stage')
            crop.growth_stage = new_stage
            crop.save()
            messages.success(request, f'{crop.name} growth stage updated to {crop.get_growth_stage_display()}!')
        except Crop.DoesNotExist:
            messages.error(request, 'Crop not found!')
    
    return redirect('users:dashboard')

@login_required
def delete_crop(request, crop_id):
    try:
        crop = Crop.objects.get(id=crop_id, user=request.user)
        crop_name = crop.name
        
        # Delete ONLY irrigation schedules for THIS specific crop
        from irrigation.models import IrrigationSchedule
        deleted_schedules = IrrigationSchedule.objects.filter(crop=crop).count()
        IrrigationSchedule.objects.filter(crop=crop).delete()  # This should ONLY delete schedules for this crop
        
        # Mark crop as inactive
        crop.is_active = False
        crop.save()
        
        messages.success(request, f'{crop_name} removed successfully! {deleted_schedules} irrigation schedules also deleted.')
    except Crop.DoesNotExist:
        messages.error(request, 'Crop not found!')
    
    return redirect('users:dashboard')