from django.urls import path
from . import views

app_name = 'irrigation'

urlpatterns = [
    path('schedules/', views.schedule_list, name='schedule_list'),
    path('cancel/<int:schedule_id>/', views.cancel_schedule, name='cancel_schedule'),
    path('complete/<int:schedule_id>/', views.complete_schedule, name='complete_schedule'),
    path('create-manual/', views.create_manual_schedule, name='create_manual_schedule'),  # ✅ NEW
    path('check-rain/', views.check_rain_now, name='check_rain_now'),
]