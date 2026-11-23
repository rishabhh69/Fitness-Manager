"""
Wellness Score Calculation Utility.

Calculates a score out of 100 based on the user's actual daily records.

Formula:
    Habit Completion (25 pts):  (completed_today / total_active_habits) * 25
    Water Intake    (20 pts):  min(water_today / daily_target, 1.0) * 20
    Workout         (20 pts):  20 if any workout logged today, else 0
    Sleep           (20 pts):  min(last_sleep_hours / preferred_hours, 1.0) * 20
    Activity        (15 pts):  15 if any activity logged today, else 0

If the user has no data, the score is 0 and each component shows 0.
"""

from django.utils import timezone
from django.db.models import Sum
from habits.models import Habit, HabitCompletion
from tracking.models import WaterLog, SleepLog, ActivityLog
from workouts.models import WorkoutLog


def calculate_wellness_score(user):
    """Return a dict with total score and breakdown."""
    today = timezone.now().date()
    profile = user.profile
    breakdown = {}

    # 1. Habit Completion (25 pts)
    active_habits = Habit.objects.filter(user=user, is_active=True).count()
    if active_habits > 0:
        completed_today = 0
        for habit in Habit.objects.filter(user=user, is_active=True):
            if HabitCompletion.objects.filter(habit=habit, date=today).exists():
                completed_today += 1
        breakdown['habits'] = round(completed_today / active_habits * 25)
    else:
        breakdown['habits'] = 0

    # 2. Water Intake (20 pts)
    water_today = WaterLog.objects.filter(user=user, date=today).aggregate(
        total=Sum('amount_ml'))['total'] or 0
    target = profile.daily_water_target_ml
    if target > 0:
        breakdown['water'] = round(min(water_today / target, 1.0) * 20)
    else:
        breakdown['water'] = 0

    # 3. Workout (20 pts)
    has_workout = WorkoutLog.objects.filter(user=user, date=today, completed=True).exists()
    breakdown['workout'] = 20 if has_workout else 0

    # 4. Sleep (20 pts)
    last_sleep = SleepLog.objects.filter(user=user).first()
    if last_sleep and profile.preferred_sleep_hours > 0:
        ratio = min(last_sleep.duration_hours / float(profile.preferred_sleep_hours), 1.0)
        breakdown['sleep'] = round(ratio * 20)
    else:
        breakdown['sleep'] = 0

    # 5. Activity (15 pts)
    has_activity = ActivityLog.objects.filter(user=user, date=today).exists()
    breakdown['activity'] = 15 if has_activity else 0

    breakdown['total'] = sum(breakdown.values())
    return breakdown
