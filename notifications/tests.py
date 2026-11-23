from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Notification
from .utils import create_notification


class NotificationTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='TestPass123!')
        self.client.login(username='testuser', password='TestPass123!')
        self.notif = create_notification(self.user, 'Test', 'Test message', 'info')

    def test_create_notification(self):
        self.assertEqual(Notification.objects.filter(user=self.user).count(), 1)
        self.assertFalse(self.notif.is_read)

    def test_notification_list(self):
        response = self.client.get(reverse('notifications:notification_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test')

    def test_mark_read(self):
        self.client.post(reverse('notifications:notification_mark_read', args=[self.notif.pk]))
        self.notif.refresh_from_db()
        self.assertTrue(self.notif.is_read)

    def test_mark_all_read(self):
        create_notification(self.user, 'Second', 'msg')
        self.client.post(reverse('notifications:notification_mark_all_read'))
        unread = Notification.objects.filter(user=self.user, is_read=False).count()
        self.assertEqual(unread, 0)

    def test_delete_notification(self):
        self.client.post(reverse('notifications:notification_delete', args=[self.notif.pk]))
        self.assertFalse(Notification.objects.filter(pk=self.notif.pk).exists())
