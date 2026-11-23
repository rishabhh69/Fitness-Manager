from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from datetime import date, timedelta
from .models import WaterLog, SleepLog, ActivityLog


class WaterTrackingTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='TestPass123!')
        self.client.login(username='testuser', password='TestPass123!')

    def test_water_log_add(self):
        response = self.client.post(reverse('tracking:water_log_add'), {
            'amount_ml': 250, 'date': date.today(), 'time': '10:00',
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(WaterLog.objects.filter(user=self.user).count(), 1)

    def test_water_daily_total(self):
        WaterLog.objects.create(user=self.user, amount_ml=250, date=date.today(), time='10:00')
        WaterLog.objects.create(user=self.user, amount_ml=500, date=date.today(), time='12:00')
        from django.db.models import Sum
        total = WaterLog.objects.filter(user=self.user, date=date.today()).aggregate(t=Sum('amount_ml'))['t']
        self.assertEqual(total, 750)

    def test_water_delete(self):
        log = WaterLog.objects.create(user=self.user, amount_ml=250, date=date.today(), time='10:00')
        response = self.client.post(reverse('tracking:water_log_delete', args=[log.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(WaterLog.objects.filter(pk=log.pk).exists())


class SleepTrackingTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='TestPass123!')
        self.client.login(username='testuser', password='TestPass123!')

    def test_sleep_duration_calculation(self):
        log = SleepLog.objects.create(
            user=self.user,
            sleep_time=timezone.now().replace(hour=23, minute=0),
            wake_time=timezone.now().replace(hour=23, minute=0) + timedelta(hours=7),
        )
        self.assertAlmostEqual(log.duration_hours, 7.0, places=0)

    def test_overnight_sleep(self):
        """Sleep crossing midnight is handled correctly."""
        sleep = timezone.now().replace(hour=23, minute=0, second=0, microsecond=0)
        wake = sleep + timedelta(hours=8)
        log = SleepLog.objects.create(user=self.user, sleep_time=sleep, wake_time=wake)
        self.assertAlmostEqual(log.duration_hours, 8.0, places=0)

    def test_sleep_tracker_page(self):
        response = self.client.get(reverse('tracking:sleep_tracker'))
        self.assertEqual(response.status_code, 200)


class ActivityTrackingTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='TestPass123!')
        self.client.login(username='testuser', password='TestPass123!')

    def test_activity_log_add(self):
        response = self.client.post(reverse('tracking:activity_log_add'), {
            'date': date.today(), 'steps': 5000,
            'walking_minutes': 30, 'running_minutes': 0,
            'cycling_minutes': 0, 'other_duration_minutes': 0,
        })
        self.assertEqual(response.status_code, 302)
        log = ActivityLog.objects.get(user=self.user)
        self.assertEqual(log.total_active_minutes, 30)

    def test_activity_tracker_page(self):
        response = self.client.get(reverse('tracking:activity_tracker'))
        self.assertEqual(response.status_code, 200)
