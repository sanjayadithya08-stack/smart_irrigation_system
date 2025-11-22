from django.contrib import admin
from .models import IrrigationSchedule

@admin.register(IrrigationSchedule)
class IrrigationScheduleAdmin(admin.ModelAdmin):
    list_display = ['crop', 'user', 'scheduled_time', 'water_amount', 'status', 'is_completed']
    list_filter = ['status', 'is_completed', 'scheduled_time']
    search_fields = ['crop__name', 'user__username']