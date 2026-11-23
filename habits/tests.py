from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from datetime import date
from .models import Habit, HabitCompletion


class HabitTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='TestPass123!')
        self.user2 = User.objects.create_user(username='otheruser', password='TestPass123!')
        self.habit = Habit.objects.create(user=self.user, name='Morning Walk', frequency='daily')

    def test_habit_create(self):
        self.client.login(username='testuser', password='TestPass123!')
        response = self.client.post(reverse('habits:habit_create'), {
            'name': 'Read Book', 'frequency': 'daily', 'target_count': 1, 'is_active': True,
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Habit.objects.filter(user=self.user, name='Read Book').exists())

    def test_habit_toggle_completion(self):
        self.client.login(username='testuser', password='TestPass123!')
        # Complete
        self.client.post(reverse('habits:habit_toggle', args=[self.habit.pk]))
        self.assertTrue(HabitCompletion.objects.filter(habit=self.habit, date=date.today()).exists())
        # Un-complete
        self.client.post(reverse('habits:habit_toggle', args=[self.habit.pk]))
        self.assertFalse(HabitCompletion.objects.filter(habit=self.habit, date=date.today()).exists())

    def test_duplicate_completion_prevented(self):
        """unique_together prevents duplicate completions on same date."""
        HabitCompletion.objects.create(habit=self.habit, date=date.today())
        with self.assertRaises(Exception):
            HabitCompletion.objects.create(habit=self.habit, date=date.today())

    def test_user_isolation(self):
        self.client.login(username='otheruser', password='TestPass123!')
        response = self.client.get(reverse('habits:habit_edit', args=[self.habit.pk]))
        self.assertEqual(response.status_code, 404)

    def test_habit_delete(self):
        self.client.login(username='testuser', password='TestPass123!')
        response = self.client.post(reverse('habits:habit_delete', args=[self.habit.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Habit.objects.filter(pk=self.habit.pk).exists())
