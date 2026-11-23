from django.db import models
from django.contrib.auth.models import User


class DailyPlan(models.Model):
    """A generated daily plan for a user."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='daily_plans')
    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.username} - Plan for {self.date}'

    class Meta:
        unique_together = ['user', 'date']
        ordering = ['-date']


class PlanItem(models.Model):
    """Individual item in a daily plan."""

    CATEGORY_CHOICES = [
        ('workout', 'Workout'),
        ('meal', 'Meal'),
        ('hydration', 'Hydration'),
        ('habit', 'Habit'),
        ('activity', 'Activity'),
    ]

    plan = models.ForeignKey(DailyPlan, on_delete=models.CASCADE, related_name='items')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    completed = models.BooleanField(default=False)
    skipped = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f'{self.category}: {self.title}'

    class Meta:
        ordering = ['order']
