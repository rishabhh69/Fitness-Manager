from django.contrib import admin
from .models import WaterLog, SleepLog, ActivityLog

@admin.register(WaterLog)
class WaterLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'amount_ml', 'date', 'time']
    list_filter = ['date']

@admin.register(SleepLog)
class SleepLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'sleep_time', 'wake_time', 'duration_hours']
    list_filter = ['sleep_time']

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'date', 'steps', 'total_active_minutes']
    list_filter = ['date']
