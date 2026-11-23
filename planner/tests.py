from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from .models import DailyPlan


class PlannerTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='TestPass123!')
        self.client.login(username='testuser', password='TestPass123!')

    def test_daily_plan_page(self):
        response = self.client.get(reverse('planner:daily_plan'))
        self.assertEqual(response.status_code, 200)

    def test_generate_plan(self):
        response = self.client.post(reverse('planner:generate_plan'))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(DailyPlan.objects.filter(user=self.user).exists())

    def test_plan_history(self):
        response = self.client.get(reverse('planner:plan_history'))
        self.assertEqual(response.status_code, 200)
