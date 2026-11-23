from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError


class WaterLog(models.Model):
    """Water intake log entry."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='water_logs')
    amount_ml = models.PositiveIntegerField(help_text='Amount in millilitres')
    date = models.DateField()
    time = models.TimeField()
    notes = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.username} - {self.amount_ml}ml on {self.date}'

    class Meta:
        ordering = ['-date', '-time']


class SleepLog(models.Model):
    """Sleep tracking entry."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sleep_logs')
    sleep_time = models.DateTimeField(help_text='When you went to bed')
    wake_time = models.DateTimeField(help_text='When you woke up')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def duration_hours(self):
        """Calculate sleep duration in hours. Handles midnight crossing."""
        if self.wake_time and self.sleep_time:
            delta = self.wake_time - self.sleep_time
            return round(delta.total_seconds() / 3600, 1)
        return 0

    def clean(self):
        if self.wake_time and self.sleep_time:
            if self.wake_time <= self.sleep_time:
                raise ValidationError('Wake time must be after sleep time.')
            delta = self.wake_time - self.sleep_time
            if delta.total_seconds() > 86400:  # 24 hours
                raise ValidationError('Sleep duration cannot exceed 24 hours.')

    def __str__(self):
        return f'{self.user.username} - {self.duration_hours}h on {self.sleep_time.date()}'

    class Meta:
        ordering = ['-sleep_time']


class ActivityLog(models.Model):
    """Daily physical activity log."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activity_logs')
    date = models.DateField()
    steps = models.PositiveIntegerField(default=0)
    walking_minutes = models.PositiveIntegerField(default=0)
    running_minutes = models.PositiveIntegerField(default=0)
    cycling_minutes = models.PositiveIntegerField(default=0)
    other_activity = models.CharField(max_length=200, blank=True)
    other_duration_minutes = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def total_active_minutes(self):
        return self.walking_minutes + self.running_minutes + self.cycling_minutes + self.other_duration_minutes

    def __str__(self):
        return f'{self.user.username} - {self.date}'

    class Meta:
        ordering = ['-date']
