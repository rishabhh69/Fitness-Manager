from django.contrib import admin
from .models import WorkoutExercise, WorkoutLog


@admin.register(WorkoutExercise)
class WorkoutExerciseAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'difficulty', 'suitable_location', 'required_equipment']
    list_filter = ['category', 'difficulty', 'suitable_location']
    search_fields = ['name', 'target_muscle_group']


@admin.register(WorkoutLog)
class WorkoutLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'exercise', 'date', 'duration_minutes', 'completed']
    list_filter = ['date', 'completed']
    search_fields = ['user__username', 'exercise__name']
