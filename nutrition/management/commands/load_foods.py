"""
Management command to load food reference data.
Run: python manage.py load_foods

NOTE: All nutritional values and prices are APPROXIMATE ESTIMATES
for educational/demonstration purposes, not medical or financial advice.
"""

from django.core.management.base import BaseCommand
from django.db import transaction
from nutrition.models import FoodItem

FOODS = [
    # Grains & Cereals
    {'name': 'Rice (Cooked)', 'category': 'grains', 'calories_per_serving': 200, 'protein_g': 4.0, 'carbs_g': 45.0, 'fat_g': 0.5, 'estimated_serving_cost': 10, 'dietary_type': 'vegan', 'serving_description': '1 bowl (150g)'},
    {'name': 'Roti / Chapati', 'category': 'grains', 'calories_per_serving': 200, 'protein_g': 6.0, 'carbs_g': 36.0, 'fat_g': 4.0, 'estimated_serving_cost': 8, 'dietary_type': 'vegan', 'serving_description': '2 rotis'},
    {'name': 'Poha', 'category': 'grains', 'calories_per_serving': 250, 'protein_g': 5.0, 'carbs_g': 45.0, 'fat_g': 7.0, 'estimated_serving_cost': 20, 'dietary_type': 'vegetarian', 'serving_description': '1 plate'},
    {'name': 'Upma', 'category': 'grains', 'calories_per_serving': 230, 'protein_g': 5.0, 'carbs_g': 35.0, 'fat_g': 8.0, 'estimated_serving_cost': 20, 'dietary_type': 'vegetarian', 'serving_description': '1 plate'},
    {'name': 'Oats Porridge', 'category': 'grains', 'calories_per_serving': 180, 'protein_g': 6.0, 'carbs_g': 32.0, 'fat_g': 3.0, 'estimated_serving_cost': 25, 'dietary_type': 'vegan', 'serving_description': '1 bowl'},
    {'name': 'Dosa', 'category': 'grains', 'calories_per_serving': 200, 'protein_g': 4.0, 'carbs_g': 30.0, 'fat_g': 7.0, 'estimated_serving_cost': 15, 'dietary_type': 'vegan', 'serving_description': '2 dosas'},
    {'name': 'Idli', 'category': 'grains', 'calories_per_serving': 150, 'protein_g': 4.0, 'carbs_g': 30.0, 'fat_g': 1.0, 'estimated_serving_cost': 15, 'dietary_type': 'vegan', 'serving_description': '3 idlis'},
    {'name': 'Paratha', 'category': 'grains', 'calories_per_serving': 260, 'protein_g': 5.0, 'carbs_g': 32.0, 'fat_g': 12.0, 'estimated_serving_cost': 15, 'dietary_type': 'vegetarian', 'serving_description': '1 paratha'},
    # Proteins
    {'name': 'Dal / Lentils', 'category': 'proteins', 'calories_per_serving': 180, 'protein_g': 12.0, 'carbs_g': 28.0, 'fat_g': 2.0, 'estimated_serving_cost': 15, 'dietary_type': 'vegan', 'serving_description': '1 bowl'},
    {'name': 'Chicken Curry', 'category': 'proteins', 'calories_per_serving': 280, 'protein_g': 25.0, 'carbs_g': 8.0, 'fat_g': 16.0, 'estimated_serving_cost': 60, 'dietary_type': 'non_vegetarian', 'serving_description': '1 serving (150g)'},
    {'name': 'Egg Omelette', 'category': 'proteins', 'calories_per_serving': 180, 'protein_g': 12.0, 'carbs_g': 2.0, 'fat_g': 14.0, 'estimated_serving_cost': 20, 'dietary_type': 'eggetarian', 'serving_description': '2 eggs'},
    {'name': 'Paneer Bhurji', 'category': 'proteins', 'calories_per_serving': 260, 'protein_g': 18.0, 'carbs_g': 5.0, 'fat_g': 20.0, 'estimated_serving_cost': 40, 'dietary_type': 'vegetarian', 'serving_description': '1 serving (100g)'},
    {'name': 'Fish Curry', 'category': 'proteins', 'calories_per_serving': 220, 'protein_g': 22.0, 'carbs_g': 6.0, 'fat_g': 12.0, 'estimated_serving_cost': 70, 'dietary_type': 'non_vegetarian', 'serving_description': '1 serving'},
    {'name': 'Rajma', 'category': 'proteins', 'calories_per_serving': 200, 'protein_g': 13.0, 'carbs_g': 32.0, 'fat_g': 2.0, 'estimated_serving_cost': 25, 'dietary_type': 'vegan', 'serving_description': '1 bowl'},
    {'name': 'Chole / Chickpeas', 'category': 'proteins', 'calories_per_serving': 210, 'protein_g': 11.0, 'carbs_g': 35.0, 'fat_g': 4.0, 'estimated_serving_cost': 25, 'dietary_type': 'vegan', 'serving_description': '1 bowl'},
    {'name': 'Tofu Stir Fry', 'category': 'proteins', 'calories_per_serving': 180, 'protein_g': 15.0, 'carbs_g': 6.0, 'fat_g': 10.0, 'estimated_serving_cost': 35, 'dietary_type': 'vegan', 'serving_description': '100g'},
    {'name': 'Sprouts Salad', 'category': 'proteins', 'calories_per_serving': 120, 'protein_g': 8.0, 'carbs_g': 18.0, 'fat_g': 2.0, 'estimated_serving_cost': 15, 'dietary_type': 'vegan', 'serving_description': '1 bowl'},
    {'name': 'Boiled Eggs', 'category': 'proteins', 'calories_per_serving': 155, 'protein_g': 13.0, 'carbs_g': 1.0, 'fat_g': 11.0, 'estimated_serving_cost': 15, 'dietary_type': 'eggetarian', 'serving_description': '2 eggs'},
    # Vegetables
    {'name': 'Mixed Vegetable Sabzi', 'category': 'vegetables', 'calories_per_serving': 120, 'protein_g': 3.0, 'carbs_g': 15.0, 'fat_g': 5.0, 'estimated_serving_cost': 20, 'dietary_type': 'vegan', 'serving_description': '1 bowl'},
    {'name': 'Palak / Spinach', 'category': 'vegetables', 'calories_per_serving': 100, 'protein_g': 5.0, 'carbs_g': 8.0, 'fat_g': 5.0, 'estimated_serving_cost': 20, 'dietary_type': 'vegan', 'serving_description': '1 bowl'},
    {'name': 'Green Salad', 'category': 'vegetables', 'calories_per_serving': 50, 'protein_g': 2.0, 'carbs_g': 10.0, 'fat_g': 0.5, 'estimated_serving_cost': 15, 'dietary_type': 'vegan', 'serving_description': '1 plate'},
    {'name': 'Aloo Gobi', 'category': 'vegetables', 'calories_per_serving': 160, 'protein_g': 4.0, 'carbs_g': 22.0, 'fat_g': 7.0, 'estimated_serving_cost': 20, 'dietary_type': 'vegan', 'serving_description': '1 bowl'},
    # Fruits
    {'name': 'Banana', 'category': 'fruits', 'calories_per_serving': 180, 'protein_g': 2.0, 'carbs_g': 46.0, 'fat_g': 0.5, 'estimated_serving_cost': 10, 'dietary_type': 'vegan', 'serving_description': '2 bananas'},
    {'name': 'Apple', 'category': 'fruits', 'calories_per_serving': 95, 'protein_g': 0.5, 'carbs_g': 25.0, 'fat_g': 0.3, 'estimated_serving_cost': 20, 'dietary_type': 'vegan', 'serving_description': '1 medium'},
    {'name': 'Orange', 'category': 'fruits', 'calories_per_serving': 62, 'protein_g': 1.0, 'carbs_g': 15.0, 'fat_g': 0.2, 'estimated_serving_cost': 15, 'dietary_type': 'vegan', 'serving_description': '1 medium'},
    {'name': 'Mango', 'category': 'fruits', 'calories_per_serving': 100, 'protein_g': 1.0, 'carbs_g': 25.0, 'fat_g': 0.5, 'estimated_serving_cost': 25, 'dietary_type': 'vegan', 'serving_description': '1 medium'},
    {'name': 'Papaya', 'category': 'fruits', 'calories_per_serving': 60, 'protein_g': 1.0, 'carbs_g': 15.0, 'fat_g': 0.3, 'estimated_serving_cost': 15, 'dietary_type': 'vegan', 'serving_description': '1 bowl'},
    # Dairy
    {'name': 'Milk', 'category': 'dairy', 'calories_per_serving': 150, 'protein_g': 8.0, 'carbs_g': 12.0, 'fat_g': 8.0, 'estimated_serving_cost': 15, 'dietary_type': 'vegetarian', 'serving_description': '1 glass (250ml)'},
    {'name': 'Curd / Yogurt', 'category': 'dairy', 'calories_per_serving': 100, 'protein_g': 5.0, 'carbs_g': 8.0, 'fat_g': 5.0, 'estimated_serving_cost': 15, 'dietary_type': 'vegetarian', 'serving_description': '1 bowl'},
    {'name': 'Lassi', 'category': 'dairy', 'calories_per_serving': 160, 'protein_g': 5.0, 'carbs_g': 25.0, 'fat_g': 4.0, 'estimated_serving_cost': 20, 'dietary_type': 'vegetarian', 'serving_description': '1 glass'},
    {'name': 'Paneer', 'category': 'dairy', 'calories_per_serving': 260, 'protein_g': 18.0, 'carbs_g': 3.0, 'fat_g': 20.0, 'estimated_serving_cost': 40, 'dietary_type': 'vegetarian', 'serving_description': '100g'},
    # Snacks
    {'name': 'Peanuts (Roasted)', 'category': 'snacks', 'calories_per_serving': 170, 'protein_g': 7.0, 'carbs_g': 6.0, 'fat_g': 14.0, 'estimated_serving_cost': 10, 'dietary_type': 'vegan', 'serving_description': '1 handful (30g)'},
    {'name': 'Almonds', 'category': 'snacks', 'calories_per_serving': 70, 'protein_g': 2.5, 'carbs_g': 2.5, 'fat_g': 6.0, 'estimated_serving_cost': 20, 'dietary_type': 'vegan', 'serving_description': '10 pieces'},
    {'name': 'Biscuits', 'category': 'snacks', 'calories_per_serving': 140, 'protein_g': 2.0, 'carbs_g': 22.0, 'fat_g': 5.0, 'estimated_serving_cost': 10, 'dietary_type': 'vegetarian', 'serving_description': '4 biscuits'},
    {'name': 'Samosa', 'category': 'snacks', 'calories_per_serving': 260, 'protein_g': 4.0, 'carbs_g': 30.0, 'fat_g': 14.0, 'estimated_serving_cost': 15, 'dietary_type': 'vegetarian', 'serving_description': '1 piece'},
    # Beverages
    {'name': 'Green Tea', 'category': 'beverages', 'calories_per_serving': 2, 'protein_g': 0.0, 'carbs_g': 0.5, 'fat_g': 0.0, 'estimated_serving_cost': 10, 'dietary_type': 'vegan', 'serving_description': '1 cup'},
    {'name': 'Chai / Tea', 'category': 'beverages', 'calories_per_serving': 50, 'protein_g': 1.0, 'carbs_g': 8.0, 'fat_g': 1.5, 'estimated_serving_cost': 10, 'dietary_type': 'vegetarian', 'serving_description': '1 cup'},
    {'name': 'Coffee', 'category': 'beverages', 'calories_per_serving': 30, 'protein_g': 1.0, 'carbs_g': 4.0, 'fat_g': 1.0, 'estimated_serving_cost': 15, 'dietary_type': 'vegetarian', 'serving_description': '1 cup'},
    {'name': 'Coconut Water', 'category': 'beverages', 'calories_per_serving': 45, 'protein_g': 0.5, 'carbs_g': 10.0, 'fat_g': 0.0, 'estimated_serving_cost': 20, 'dietary_type': 'vegan', 'serving_description': '1 glass'},
    {'name': 'Buttermilk / Chaas', 'category': 'beverages', 'calories_per_serving': 40, 'protein_g': 2.0, 'carbs_g': 5.0, 'fat_g': 1.0, 'estimated_serving_cost': 10, 'dietary_type': 'vegetarian', 'serving_description': '1 glass'},
    # Legumes
    {'name': 'Moong Dal', 'category': 'legumes', 'calories_per_serving': 170, 'protein_g': 12.0, 'carbs_g': 26.0, 'fat_g': 1.5, 'estimated_serving_cost': 15, 'dietary_type': 'vegan', 'serving_description': '1 bowl'},
    {'name': 'Masoor Dal', 'category': 'legumes', 'calories_per_serving': 180, 'protein_g': 13.0, 'carbs_g': 28.0, 'fat_g': 1.0, 'estimated_serving_cost': 15, 'dietary_type': 'vegan', 'serving_description': '1 bowl'},
]


class Command(BaseCommand):
    help = 'Load food item reference data into the database.'

    @transaction.atomic
    def handle(self, *args, **options):
        created_count = 0
        for food_data in FOODS:
            _, created = FoodItem.objects.get_or_create(
                name=food_data['name'],
                defaults=food_data,
            )
            if created:
                created_count += 1

        self.stdout.write(self.style.SUCCESS(f'Loaded {created_count} new food items. Total: {FoodItem.objects.count()}.'))
