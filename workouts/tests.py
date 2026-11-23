from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from datetime import date
from .models import WorkoutExercise, WorkoutLog


class WorkoutTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='TestPass123!')
        self.user2 = User.objects.create_user(username='otheruser', password='TestPass123!')
        self.exercise = WorkoutExercise.objects.create(
            name='Test Push-ups', category='strength', difficulty='beginner',
            target_muscle_group='Chest', required_equipment='None',
            suitable_location='any', estimated_duration_minutes=10,
        )
        self.log = WorkoutLog.objects.create(
            user=self.user, exercise=self.exercise, date=date.today(),
            duration_minutes=15, completed=True,
        )

    def test_exercise_list_requires_login(self):
        response = self.client.get(reverse('workouts:exercise_list'))
        self.assertEqual(response.status_code, 302)

    def test_exercise_list(self):
        self.client.login(username='testuser', password='TestPass123!')
        response = self.client.get(reverse('workouts:exercise_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Push-ups')

    def test_workout_log_create(self):
        self.client.login(username='testuser', password='TestPass123!')
        response = self.client.post(reverse('workouts:workout_log_create'), {
            'exercise': self.exercise.pk, 'date': date.today(),
            'duration_minutes': 20, 'completed': True,
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(WorkoutLog.objects.filter(user=self.user).count(), 2)

    def test_workout_log_edit_own(self):
        self.client.login(username='testuser', password='TestPass123!')
        response = self.client.post(reverse('workouts:workout_log_edit', args=[self.log.pk]), {
            'exercise': self.exercise.pk, 'date': date.today(),
            'duration_minutes': 25, 'completed': True,
        })
        self.assertEqual(response.status_code, 302)
        self.log.refresh_from_db()
        self.assertEqual(self.log.duration_minutes, 25)

    def test_workout_log_delete_own(self):
        self.client.login(username='testuser', password='TestPass123!')
        response = self.client.post(reverse('workouts:workout_log_delete', args=[self.log.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(WorkoutLog.objects.filter(pk=self.log.pk).exists())

    def test_user_isolation(self):
        """User cannot edit another user's workout log."""
        self.client.login(username='otheruser', password='TestPass123!')
        response = self.client.get(reverse('workouts:workout_log_edit', args=[self.log.pk]))
        self.assertEqual(response.status_code, 404)

    def test_workout_history(self):
        self.client.login(username='testuser', password='TestPass123!')
        response = self.client.get(reverse('workouts:workout_history'))
        self.assertEqual(response.status_code, 200)
