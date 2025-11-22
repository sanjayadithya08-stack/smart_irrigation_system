from django.contrib import admin
from .models import Crop

@admin.register(Crop)
class CropAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'planting_date', 'growth_stage', 'is_active']
    list_filter = ['growth_stage', 'is_active', 'planting_date']
    search_fields = ['name', 'user__username']