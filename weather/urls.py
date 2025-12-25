from django.urls import path
from . import views

app_name = 'weather'

urlpatterns = [
    path('fetch/', views.fetch_weather, name='fetch'),
    path('forecast/', views.weather_forecast, name='forecast'),  # Add this line
]