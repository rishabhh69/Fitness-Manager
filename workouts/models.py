from django.db import models
from django.contrib.auth.models import User


class WorkoutExercise(models.Model):
    """Shared reference data: exercises available for all users."""

    CATEGORY_CHOICES = [
        ('cardio', 'Cardio'),
        ('strength', 'Strength'),
        ('flexibility', 'Flexibility'),
        ('hiit', 'HIIT'),
        ('sports', 'Sports'),
    ]

    DIFFICULTY_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]

    LOCATION_CHOICES = [
        ('home', 'Home'),
        ('gym', 'Gym'),
        ('outdoors', 'Outdoors'),
        ('any', 'Any'),
    ]

    name = models.CharField(max_length=200, unique=True)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES)
    description = models.TextField(blank=True)
    target_muscle_group = models.CharField(max_length=100, blank=True)
    required_equipment = models.CharField(max_length=200, blank=True, default='None')
    suitable_location = models.CharField(max_length=20, choices=LOCATION_CHOICES, default='any')
    estimated_duration_minutes = models.PositiveIntegerField(default=15)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['category', 'name']
        verbose_name = 'Exercise'
        verbose_name_plural = 'Exercises'


class WorkoutLog(models.Model):
    """User's workout log entry."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='workout_logs')
    exercise = models.ForeignKey(WorkoutExercise, on_delete=models.CASCADE)
    date = models.DateField()
    duration_minutes = models.PositiveIntegerField(help_text='Duration in minutes')
    sets = models.PositiveIntegerField(null=True, blank=True)
    repetitions = models.PositiveIntegerField(null=True, blank=True)
    notes = models.TextField(blank=True)
    completed = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.username} - {self.exercise.name} on {self.date}'

    class Meta:
        ordering = ['-date', '-created_at']
        verbose_name = 'Workout Log'
        verbose_name_plural = 'Workout Logs'
