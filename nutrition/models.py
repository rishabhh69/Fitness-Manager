from django.db import models
from django.contrib.auth.models import User


class FoodItem(models.Model):
    """Shared reference data: food items with nutritional info."""

    CATEGORY_CHOICES = [
        ('grains', 'Grains & Cereals'),
        ('proteins', 'Proteins'),
        ('vegetables', 'Vegetables'),
        ('fruits', 'Fruits'),
        ('dairy', 'Dairy'),
        ('snacks', 'Snacks'),
        ('beverages', 'Beverages'),
        ('legumes', 'Legumes'),
    ]

    DIETARY_CHOICES = [
        ('vegetarian', 'Vegetarian'),
        ('non_vegetarian', 'Non-Vegetarian'),
        ('vegan', 'Vegan'),
        ('eggetarian', 'Eggetarian'),
    ]

    name = models.CharField(max_length=200, unique=True)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    calories_per_serving = models.PositiveIntegerField()
    protein_g = models.DecimalField(max_digits=5, decimal_places=1)
    carbs_g = models.DecimalField(max_digits=5, decimal_places=1)
    fat_g = models.DecimalField(max_digits=5, decimal_places=1)
    estimated_serving_cost = models.DecimalField(max_digits=6, decimal_places=2,
                                                  help_text='Approximate cost in INR per serving')
    dietary_type = models.CharField(max_length=20, choices=DIETARY_CHOICES, default='vegetarian')
    serving_description = models.CharField(max_length=100, default='1 serving',
                                            help_text='e.g. 1 bowl, 2 rotis, 1 glass')

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['category', 'name']


class MealLog(models.Model):
    """User's meal log entry."""

    MEAL_TYPE_CHOICES = [
        ('breakfast', 'Breakfast'),
        ('lunch', 'Lunch'),
        ('dinner', 'Dinner'),
        ('snack', 'Snack'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='meal_logs')
    food_item = models.ForeignKey(FoodItem, on_delete=models.CASCADE)
    meal_type = models.CharField(max_length=20, choices=MEAL_TYPE_CHOICES)
    servings = models.DecimalField(max_digits=4, decimal_places=1, default=1)
    date = models.DateField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def total_calories(self):
        return round(self.food_item.calories_per_serving * float(self.servings))

    @property
    def total_protein(self):
        return round(float(self.food_item.protein_g) * float(self.servings), 1)

    @property
    def total_carbs(self):
        return round(float(self.food_item.carbs_g) * float(self.servings), 1)

    @property
    def total_fat(self):
        return round(float(self.food_item.fat_g) * float(self.servings), 1)

    @property
    def total_cost(self):
        return round(float(self.food_item.estimated_serving_cost) * float(self.servings), 2)

    def __str__(self):
        return f'{self.user.username} - {self.food_item.name} ({self.meal_type}) on {self.date}'

    class Meta:
        ordering = ['-date', '-created_at']
