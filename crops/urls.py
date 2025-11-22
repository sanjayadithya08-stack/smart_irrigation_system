from django.urls import path
from . import views

app_name = 'crops'

urlpatterns = [
    path('suggest/', views.crop_suggestion, name='suggest'),
    path('add/', views.add_crop, name='add'),
]