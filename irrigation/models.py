from django.db import models
from django.conf import settings
from crops.models import Crop

class IrrigationSchedule(models.Model):
    STATUS_CHOICES = [
        ('auto', 'Automatic'),
        ('manual', 'Manual'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE)
    scheduled_time = models.DateTimeField()
    water_amount = models.FloatField(help_text="Liters")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='auto')
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['scheduled_time']
    
    def __str__(self):
        return f"{self.crop.name} - {self.scheduled_time}"