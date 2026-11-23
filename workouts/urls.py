from django.urls import path
from . import views

app_name = 'workouts'

urlpatterns = [
    path('', views.exercise_list, name='exercise_list'),
    path('log/add/', views.workout_log_create, name='workout_log_create'),
    path('log/<int:pk>/edit/', views.workout_log_edit, name='workout_log_edit'),
    path('log/<int:pk>/delete/', views.workout_log_delete, name='workout_log_delete'),
    path('history/', views.workout_history, name='workout_history'),
    path('summary/', views.workout_summary, name='workout_summary'),
]
