from datetime import datetime, timedelta
from django.utils import timezone
from .models import Crop

def auto_update_growth_stages():
    """
    Automatically update crop growth stages based on days since planting
    """
    results = []
    
    # Growth stage timeline (days since planting)
    STAGE_TIMELINE = {
        'seedling': (0, 14),      # 0-14 days
        'vegetative': (15, 45),   # 15-45 days
        'flowering': (46, 75),    # 46-75 days
        'fruiting': (76, 100),    # 76-100 days
        'harvest': (101, 999),    # 101+ days
    }
    
    today = timezone.now().date()
    
    # Get all active crops
    active_crops = Crop.objects.filter(is_active=True)
    
    for crop in active_crops:
        days_since_planting = (today - crop.planting_date).days
        
        # Determine appropriate stage
        new_stage = None
        for stage, (min_days, max_days) in STAGE_TIMELINE.items():
            if min_days <= days_since_planting <= max_days:
                new_stage = stage
                break
        
        # Update if stage changed
        if new_stage and crop.growth_stage != new_stage:
            old_stage = crop.get_growth_stage_display()
            crop.growth_stage = new_stage
            crop.save()
            
            results.append(f"Updated {crop.name} (planted {days_since_planting} days ago): {old_stage} → {crop.get_growth_stage_display()}")
    
    return results


def get_days_since_planting(crop):
    """
    Get number of days since crop was planted
    """
    today = timezone.now().date()
    return (today - crop.planting_date).days


def get_expected_stage(days_since_planting):
    """
    Get expected growth stage based on days
    """
    if days_since_planting <= 14:
        return 'seedling'
    elif days_since_planting <= 45:
        return 'vegetative'
    elif days_since_planting <= 75:
        return 'flowering'
    elif days_since_planting <= 100:
        return 'fruiting'
    else:
        return 'harvest'