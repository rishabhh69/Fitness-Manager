from django.contrib import admin
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'full_name', 'fitness_goal', 'dietary_preference', 'workout_location']
    list_filter = ['fitness_goal', 'dietary_preference', 'workout_location', 'fitness_experience']
    search_fields = ['user__username', 'full_name']
