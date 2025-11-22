from django.contrib import admin
from .models import WeatherData

@admin.register(WeatherData)
class WeatherDataAdmin(admin.ModelAdmin):
    list_display = ['location', 'temperature', 'humidity', 'rain_probability', 'fetched_at']
    list_filter = ['location', 'fetched_at']
    search_fields = ['location']