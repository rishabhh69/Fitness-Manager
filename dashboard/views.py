import json
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Sum
from datetime import timedelta

from .utils import calculate_wellness_score
from habits.models import Habit, HabitCompletion
from tracking.models import WaterLog, SleepLog, ActivityLog
from workouts.models import WorkoutLog
from nutrition.models import MealLog
from notifications.models import Notification


@login_required
def dashboard_home(request):
    """Main dashboard with real data from the database."""
    today = timezone.now().date()
    profile = request.user.profile

    # Wellness score
    score = calculate_wellness_score(request.user)

    # Today's habits
    active_habits = Habit.objects.filter(user=request.user, is_active=True).count()
    completed_habits = 0
    for h in Habit.objects.filter(user=request.user, is_active=True):
        if HabitCompletion.objects.filter(habit=h, date=today).exists():
            completed_habits += 1

    # Water
    water_today = WaterLog.objects.filter(user=request.user, date=today).aggregate(
        t=Sum('amount_ml'))['t'] or 0
    water_target = profile.daily_water_target_ml

    # Today's workouts
    workouts_today = WorkoutLog.objects.filter(user=request.user, date=today).count()
    workout_minutes = WorkoutLog.objects.filter(user=request.user, date=today).aggregate(
        t=Sum('duration_minutes'))['t'] or 0

    # Today's meals
    meals_today = MealLog.objects.filter(user=request.user, date=today).select_related('food_item')
    calories_today = sum(m.total_calories for m in meals_today)

    # Latest sleep
    last_sleep = SleepLog.objects.filter(user=request.user).first()
    sleep_hours = last_sleep.duration_hours if last_sleep else 0

    # Today's activity
    activity_today = ActivityLog.objects.filter(user=request.user, date=today)
    steps_today = activity_today.aggregate(s=Sum('steps'))['s'] or 0

    # Recent notifications
    recent_notifs = Notification.objects.filter(user=request.user, is_read=False)[:5]

    context = {
        'today': today,
        'profile': profile,
        'score': score,
        'active_habits': active_habits,
        'completed_habits': completed_habits,
        'water_today': water_today,
        'water_target': water_target,
        'workouts_today': workouts_today,
        'workout_minutes': workout_minutes,
        'calories_today': calories_today,
        'sleep_hours': sleep_hours,
        'steps_today': steps_today,
        'recent_notifs': recent_notifs,
    }
    return render(request, 'dashboard/dashboard.html', context)


@login_required
def progress_view(request):
    """Progress analytics page with chart data from the database."""
    today = timezone.now().date()

    # Last 7 days data for charts
    labels = []
    water_data = []
    workout_data = []
    calorie_data = []
    sleep_data = []
    step_data = []

    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        labels.append(day.strftime('%a %d'))

        # Water
        w = WaterLog.objects.filter(user=request.user, date=day).aggregate(
            t=Sum('amount_ml'))['t'] or 0
        water_data.append(w)

        # Workout duration
        wd = WorkoutLog.objects.filter(user=request.user, date=day).aggregate(
            t=Sum('duration_minutes'))['t'] or 0
        workout_data.append(wd)

        # Calories
        meals = MealLog.objects.filter(user=request.user, date=day).select_related('food_item')
        cal = sum(m.total_calories for m in meals)
        calorie_data.append(cal)

        # Sleep
        sl = SleepLog.objects.filter(user=request.user, sleep_time__date=day).first()
        sleep_data.append(sl.duration_hours if sl else 0)

        # Steps
        st = ActivityLog.objects.filter(user=request.user, date=day).aggregate(
            s=Sum('steps'))['s'] or 0
        step_data.append(st)

    # Habit completion rate for the week
    active_habits = Habit.objects.filter(user=request.user, is_active=True)
    habit_total = 0
    habit_completed = 0
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        for h in active_habits:
            habit_total += 1
            if HabitCompletion.objects.filter(habit=h, date=day).exists():
                habit_completed += 1
    habit_rate = round(habit_completed / habit_total * 100) if habit_total > 0 else 0

    chart_data = {
        'labels': labels,
        'water': water_data,
        'workout': workout_data,
        'calories': calorie_data,
        'sleep': sleep_data,
        'steps': step_data,
    }

    context = {
        'chart_data_json': json.dumps(chart_data),
        'habit_rate': habit_rate,
    }
    return render(request, 'analytics/progress.html', context)
