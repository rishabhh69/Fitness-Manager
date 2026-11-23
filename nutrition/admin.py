from django.contrib import admin
from .models import FoodItem, MealLog


@admin.register(FoodItem)
class FoodItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'calories_per_serving', 'dietary_type', 'estimated_serving_cost']
    list_filter = ['category', 'dietary_type']
    search_fields = ['name']


@admin.register(MealLog)
class MealLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'food_item', 'meal_type', 'servings', 'date']
    list_filter = ['meal_type', 'date']
    search_fields = ['user__username', 'food_item__name']
