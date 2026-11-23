from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from datetime import date
from .models import FoodItem, MealLog


class NutritionTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='TestPass123!')
        self.food = FoodItem.objects.create(
            name='Test Rice', category='grains', calories_per_serving=200,
            protein_g=4, carbs_g=45, fat_g=0.5, estimated_serving_cost=10,
            dietary_type='vegan', serving_description='1 bowl',
        )
        self.log = MealLog.objects.create(
            user=self.user, food_item=self.food, meal_type='lunch',
            servings=1.5, date=date.today(),
        )

    def test_calorie_calculation(self):
        self.assertEqual(self.log.total_calories, 300)  # 200 * 1.5

    def test_cost_calculation(self):
        self.assertEqual(self.log.total_cost, 15.0)  # 10 * 1.5

    def test_protein_calculation(self):
        self.assertEqual(self.log.total_protein, 6.0)  # 4 * 1.5

    def test_food_list(self):
        self.client.login(username='testuser', password='TestPass123!')
        response = self.client.get(reverse('nutrition:food_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Rice')

    def test_meal_log_create(self):
        self.client.login(username='testuser', password='TestPass123!')
        response = self.client.post(reverse('nutrition:meal_log_create'), {
            'food_item': self.food.pk, 'meal_type': 'breakfast',
            'servings': 1, 'date': date.today(),
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(MealLog.objects.filter(user=self.user).count(), 2)

    def test_meal_log_delete(self):
        self.client.login(username='testuser', password='TestPass123!')
        response = self.client.post(reverse('nutrition:meal_log_delete', args=[self.log.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(MealLog.objects.filter(pk=self.log.pk).exists())

    def test_budget_recommendations(self):
        self.client.login(username='testuser', password='TestPass123!')
        response = self.client.get(reverse('nutrition:meal_recommendations'))
        self.assertEqual(response.status_code, 200)
