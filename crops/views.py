from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Crop
from datetime import datetime, timedelta

@login_required
def crop_suggestion(request):
    # Simple AI logic based on location and soil
    suggestions = {
        'loamy': ['Wheat', 'Rice', 'Corn', 'Tomato'],
        'clay': ['Rice', 'Lettuce', 'Broccoli'],
        'sandy': ['Carrot', 'Potato', 'Radish'],
        'silt': ['Rice', 'Wheat', 'Soybean'],
    }
    
    user_soil = request.user.soil_type.lower() if request.user.soil_type else 'loamy'
    recommended_crops = suggestions.get(user_soil, ['Rice', 'Wheat', 'Corn'])
    
    context = {
        'recommended_crops': recommended_crops,
        'soil_type': user_soil,
    }
    
    return render(request, 'crops/suggestion.html', context)

@login_required
def add_crop(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        planting_date = request.POST.get('planting_date')
        soil_type = request.POST.get('soil_type')
        water_requirement = request.POST.get('water_requirement')
        irrigation_frequency = request.POST.get('irrigation_frequency')
        
        # Calculate harvest date (assume 90 days growth period)
        planting_date_obj = datetime.strptime(planting_date, '%Y-%m-%d')
        harvest_date = planting_date_obj + timedelta(days=90)
        
        Crop.objects.create(
            user=request.user,
            name=name,
            planting_date=planting_date,
            expected_harvest_date=harvest_date,
            soil_type=soil_type,
            water_requirement=water_requirement,
            irrigation_frequency=irrigation_frequency
        )
        
        messages.success(request, f'{name} added successfully!')
        return redirect('users:dashboard')
    
    return render(request, 'crops/add_crop.html')