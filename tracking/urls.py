from django.urls import path
from . import views

app_name = 'tracking'

urlpatterns = [
    # Water
    path('water/', views.water_tracker, name='water_tracker'),
    path('water/add/', views.water_log_add, name='water_log_add'),
    path('water/<int:pk>/delete/', views.water_log_delete, name='water_log_delete'),
    # Sleep
    path('sleep/', views.sleep_tracker, name='sleep_tracker'),
    path('sleep/add/', views.sleep_log_add, name='sleep_log_add'),
    path('sleep/<int:pk>/edit/', views.sleep_log_edit, name='sleep_log_edit'),
    path('sleep/<int:pk>/delete/', views.sleep_log_delete, name='sleep_log_delete'),
    # Activity
    path('activity/', views.activity_tracker, name='activity_tracker'),
    path('activity/add/', views.activity_log_add, name='activity_log_add'),
    path('activity/<int:pk>/edit/', views.activity_log_edit, name='activity_log_edit'),
    path('activity/<int:pk>/delete/', views.activity_log_delete, name='activity_log_delete'),
]
