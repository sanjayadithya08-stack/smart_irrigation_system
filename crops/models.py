from django.db import models
from django.conf import settings

class Crop(models.Model):
    GROWTH_STAGES = [
        ('seedling', 'Seedling'),
        ('vegetative', 'Vegetative'),
        ('flowering', 'Flowering'),
        ('fruiting', 'Fruiting'),
        ('harvest', 'Ready for Harvest'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    planting_date = models.DateField()
    expected_harvest_date = models.DateField()
    soil_type = models.CharField(max_length=100)
    growth_stage = models.CharField(max_length=20, choices=GROWTH_STAGES, default='seedling')
    water_requirement = models.FloatField(help_text="Liters per day")
    irrigation_frequency = models.IntegerField(help_text="Times per day")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} - {self.user.username}"