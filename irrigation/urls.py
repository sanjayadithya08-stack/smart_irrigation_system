from django.urls import path
from . import views

app_name = 'irrigation'

urlpatterns = [
    path('schedule/', views.schedule_list, name='schedule_list'),
    path('cancel/<int:schedule_id>/', views.cancel_schedule, name='cancel_schedule'),
    path('check-rain/', views.check_rain_now, name='check_rain'),  # Add this
]