from django.urls import path
from . import views

app_name = 'crops'

urlpatterns = [
    path('suggest/', views.crop_suggestion, name='suggest'),
    path('add/', views.add_crop, name='add'),
    path('update-stage/<int:crop_id>/', views.update_growth_stage, name='update_stage'),
    path('delete/<int:crop_id>/', views.delete_crop, name='delete'),  # Add this line
]