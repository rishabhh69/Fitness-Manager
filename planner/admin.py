from django.contrib import admin
from .models import DailyPlan, PlanItem

@admin.register(DailyPlan)
class DailyPlanAdmin(admin.ModelAdmin):
    list_display = ['user', 'date', 'created_at']
    list_filter = ['date']

@admin.register(PlanItem)
class PlanItemAdmin(admin.ModelAdmin):
    list_display = ['plan', 'category', 'title', 'completed', 'skipped']
    list_filter = ['category', 'completed']
