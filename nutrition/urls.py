from django.urls import path
from . import views

app_name = 'nutrition'

urlpatterns = [
    path('', views.food_list, name='food_list'),
    path('log/add/', views.meal_log_create, name='meal_log_create'),
    path('log/<int:pk>/edit/', views.meal_log_edit, name='meal_log_edit'),
    path('log/<int:pk>/delete/', views.meal_log_delete, name='meal_log_delete'),
    path('history/', views.meal_history, name='meal_history'),
    path('recommendations/', views.meal_recommendations_view, name='meal_recommendations'),
]
