from django.db import models
from django.conf import settings

class WeatherData(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    location = models.CharField(max_length=255)
    temperature = models.FloatField()
    humidity = models.FloatField()
    rain_probability = models.FloatField()
    weather_description = models.CharField(max_length=255)
    fetched_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-fetched_at']
    
    def __str__(self):
        return f"{self.location} - {self.fetched_at.date()}"