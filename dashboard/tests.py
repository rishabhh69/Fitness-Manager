from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from .utils import calculate_wellness_score


class DashboardTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='TestPass123!')
        self.client.login(username='testuser', password='TestPass123!')

    def test_dashboard_loads(self):
        response = self.client.get(reverse('dashboard:home'))
        self.assertEqual(response.status_code, 200)

    def test_dashboard_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse('dashboard:home'))
        self.assertEqual(response.status_code, 302)

    def test_wellness_score_empty_state(self):
        """Score is 0 when user has no data."""
        score = calculate_wellness_score(self.user)
        self.assertEqual(score['total'], 0)

    def test_progress_page(self):
        response = self.client.get(reverse('dashboard:progress'))
        self.assertEqual(response.status_code, 200)
