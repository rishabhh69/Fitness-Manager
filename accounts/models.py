from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError


class UserProfile(models.Model):
    """Extended profile for each user with wellness preferences."""

    FITNESS_GOAL_CHOICES = [
        ('general_fitness', 'General Fitness'),
        ('weight_management', 'Weight Management'),
        ('muscle_building', 'Muscle Building'),
        ('improved_stamina', 'Improved Stamina'),
        ('healthy_lifestyle', 'Healthy Lifestyle'),
    ]

    FITNESS_EXPERIENCE_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]

    DIETARY_CHOICES = [
        ('vegetarian', 'Vegetarian'),
        ('non_vegetarian', 'Non-Vegetarian'),
        ('vegan', 'Vegan'),
        ('eggetarian', 'Eggetarian'),
    ]

    WORKOUT_LOCATION_CHOICES = [
        ('home', 'Home'),
        ('gym', 'Gym'),
        ('outdoors', 'Outdoors'),
    ]

    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
        ('prefer_not_to_say', 'Prefer not to say'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    full_name = models.CharField(max_length=200, blank=True)
    age = models.PositiveIntegerField(null=True, blank=True)
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES, blank=True)
    height_cm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True,
                                     help_text='Height in centimetres')
    weight_kg = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True,
                                     help_text='Weight in kilograms')
    fitness_goal = models.CharField(max_length=30, choices=FITNESS_GOAL_CHOICES, default='general_fitness')
    fitness_experience = models.CharField(max_length=20, choices=FITNESS_EXPERIENCE_CHOICES, default='beginner')
    dietary_preference = models.CharField(max_length=20, choices=DIETARY_CHOICES, default='vegetarian')
    daily_workout_minutes = models.PositiveIntegerField(default=30, help_text='Available daily workout time in minutes')
    monthly_food_budget = models.DecimalField(max_digits=8, decimal_places=2, default=5000,
                                               help_text='Monthly food budget in INR')
    workout_location = models.CharField(max_length=20, choices=WORKOUT_LOCATION_CHOICES, default='home')
    available_equipment = models.TextField(blank=True, help_text='Comma-separated list of equipment, e.g. dumbbells, resistance band')
    preferred_sleep_hours = models.DecimalField(max_digits=3, decimal_places=1, default=8.0)
    daily_water_target_ml = models.PositiveIntegerField(default=2500, help_text='Daily water target in millilitres')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.full_name or self.user.username

    def clean(self):
        """Validate sensible ranges for numeric fields."""
        if self.height_cm is not None and self.height_cm <= 0:
            raise ValidationError({'height_cm': 'Height must be a positive number.'})
        if self.weight_kg is not None and self.weight_kg <= 0:
            raise ValidationError({'weight_kg': 'Weight must be a positive number.'})
        if self.monthly_food_budget < 0:
            raise ValidationError({'monthly_food_budget': 'Budget cannot be negative.'})

    class Meta:
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'
