from django.db import models
from django.conf import settings
from crops.models import Crop

class IrrigationSchedule(models.Model):
    STATUS_CHOICES = [
        ('auto', 'Automatic'),
        ('manual', 'Manual'),
        ('paused', 'Paused - Rain Expected'),
        ('resumed', 'Resumed - No Rain'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE)
    scheduled_time = models.DateTimeField()
    water_amount = models.FloatField(help_text="Liters")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='auto')
    is_completed = models.BooleanField(default=False)
    notes = models.CharField(max_length=255, blank=True, null=True)
    
    # New fields for rain monitoring
    rain_expected_until = models.DateTimeField(null=True, blank=True)
    is_paused_for_rain = models.BooleanField(default=False)
    auto_resume_after_rain_check = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['scheduled_time']
    
    def __str__(self):
        return f"{self.crop.name} - {self.scheduled_time}"