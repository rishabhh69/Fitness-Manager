from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import UserProfile


class AccountsTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='TestPass123!', email='test@example.com')

    def test_profile_auto_created(self):
        """UserProfile is automatically created when User is created."""
        self.assertTrue(hasattr(self.user, 'profile'))
        self.assertIsInstance(self.user.profile, UserProfile)

    def test_register_page_loads(self):
        response = self.client.get(reverse('accounts:register'))
        self.assertEqual(response.status_code, 200)

    def test_register_new_user(self):
        response = self.client.post(reverse('accounts:register'), {
            'username': 'newuser', 'email': 'new@example.com',
            'password1': 'StrongPass99!', 'password2': 'StrongPass99!',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_login(self):
        response = self.client.post(reverse('accounts:login'), {
            'username': 'testuser', 'password': 'TestPass123!',
        })
        self.assertEqual(response.status_code, 302)

    def test_logout(self):
        self.client.login(username='testuser', password='TestPass123!')
        response = self.client.get(reverse('accounts:logout'))
        self.assertEqual(response.status_code, 302)

    def test_profile_requires_login(self):
        response = self.client.get(reverse('accounts:profile'))
        self.assertEqual(response.status_code, 302)

    def test_profile_view(self):
        self.client.login(username='testuser', password='TestPass123!')
        response = self.client.get(reverse('accounts:profile'))
        self.assertEqual(response.status_code, 200)

    def test_profile_edit(self):
        self.client.login(username='testuser', password='TestPass123!')
        response = self.client.post(reverse('accounts:profile_edit'), {
            'full_name': 'Test User', 'fitness_goal': 'general_fitness',
            'fitness_experience': 'beginner', 'dietary_preference': 'vegetarian',
            'daily_workout_minutes': 30, 'monthly_food_budget': 5000,
            'workout_location': 'home', 'preferred_sleep_hours': 8,
            'daily_water_target_ml': 2500,
        })
        self.assertEqual(response.status_code, 302)
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.full_name, 'Test User')
