from django.db import models
from django.contrib.auth.models import User


class Notification(models.Model):
    """Internal notification for users."""

    TYPE_CHOICES = [
        ('info', 'Info'),
        ('reminder', 'Reminder'),
        ('achievement', 'Achievement'),
        ('plan', 'Plan'),
        ('report', 'Report'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications_list')
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='info')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.title} - {self.user.username}'

    class Meta:
        ordering = ['-created_at']
