from django.urls import path
from . import views

app_name = 'irrigation'

urlpatterns = [
    path('schedule/', views.schedule_list, name='schedule_list'),
]