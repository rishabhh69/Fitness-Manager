from django.urls import path
from . import views

app_name = 'planner'

urlpatterns = [
    path('', views.daily_plan, name='daily_plan'),
    path('generate/', views.generate_plan, name='generate_plan'),
    path('item/<int:pk>/toggle/', views.plan_item_toggle, name='plan_item_toggle'),
    path('history/', views.plan_history, name='plan_history'),
]
