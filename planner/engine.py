"""
Rule-Based Recommendation Engine for LifeFit Daily Planner.

This engine generates personalized daily plans using the user's profile
preferences and actual database records. No external AI APIs are used.

How it works:
1. WORKOUT: Filters exercises by user's location, equipment, experience level,
   and available workout time. Selects exercises that fit within the time budget.
2. MEALS: Filters foods by dietary preference, suggests affordable options
   within the user's daily food budget (monthly_budget / 30).
3. HYDRATION: Creates reminders based on the user's daily water target.
4. HABITS: Includes the user's active habits that haven't been completed today.
5. ACTIVITY: Suggests activity based on fitness goal.
"""

import random
from django.utils import timezone
from workouts.models import WorkoutExercise
from nutrition.models import FoodItem
from habits.models import Habit, HabitCompletion
from tracking.models import WaterLog
from django.db.models import Sum


def generate_plan_items(user):
    """
    Generate a list of plan item dicts based on user's profile and data.
    Returns a list of dicts with keys: category, title, description, order.
    """
    profile = user.profile
    items = []
    order = 0

    # ---- 1. WORKOUT RECOMMENDATIONS ----
    exercises = WorkoutExercise.objects.all()

    # Filter by location
    loc = profile.workout_location
    if loc != 'any':
        exercises = exercises.filter(suitable_location__in=[loc, 'any'])

    # Filter by difficulty based on experience
    exp = profile.fitness_experience
    if exp == 'beginner':
        exercises = exercises.filter(difficulty='beginner')
    elif exp == 'intermediate':
        exercises = exercises.filter(difficulty__in=['beginner', 'intermediate'])
    # advanced can do all

    # Filter by equipment
    equipment_list = [e.strip().lower() for e in profile.available_equipment.split(',') if e.strip()]
    if equipment_list:
        from django.db.models import Q
        q = Q(required_equipment__iexact='None')
        for eq in equipment_list:
            q |= Q(required_equipment__icontains=eq)
        exercises = exercises.filter(q)
    else:
        # No equipment listed - only suggest bodyweight
        exercises = exercises.filter(required_equipment__iexact='None')

    # Select exercises that fit within available time
    available_time = profile.daily_workout_minutes
    exercise_list = list(exercises)
    random.shuffle(exercise_list)

    total_time = 0
    selected = []
    for ex in exercise_list:
        if total_time + ex.estimated_duration_minutes <= available_time:
            selected.append(ex)
            total_time += ex.estimated_duration_minutes
        if len(selected) >= 3:
            break

    for ex in selected:
        order += 1
        items.append({
            'category': 'workout',
            'title': ex.name,
            'description': f'{ex.get_category_display()} • {ex.estimated_duration_minutes} min • {ex.target_muscle_group or "Full body"}',
            'order': order,
        })

    if not selected:
        order += 1
        items.append({
            'category': 'workout',
            'title': 'Take a 15-minute walk',
            'description': 'No matching exercises found. A short walk is a great start!',
            'order': order,
        })

    # ---- 2. MEAL RECOMMENDATIONS ----
    pref = profile.dietary_preference
    if pref == 'vegan':
        allowed = ['vegan']
    elif pref == 'vegetarian':
        allowed = ['vegetarian', 'vegan']
    elif pref == 'eggetarian':
        allowed = ['vegetarian', 'vegan', 'eggetarian']
    else:
        allowed = ['vegetarian', 'non_vegetarian', 'vegan', 'eggetarian']

    daily_budget = float(profile.monthly_food_budget) / 30
    foods = FoodItem.objects.filter(dietary_type__in=allowed).order_by('estimated_serving_cost')

    meal_map = {
        'Breakfast': ['grains', 'dairy', 'fruits'],
        'Lunch': ['grains', 'proteins', 'vegetables', 'legumes'],
        'Dinner': ['grains', 'proteins', 'vegetables', 'legumes'],
    }

    for meal_name, cats in meal_map.items():
        meal_food = foods.filter(category__in=cats).first()
        if meal_food:
            order += 1
            items.append({
                'category': 'meal',
                'title': f'{meal_name}: {meal_food.name}',
                'description': f'{meal_food.calories_per_serving} kcal • ~₹{meal_food.estimated_serving_cost} • {meal_food.serving_description}',
                'order': order,
            })

    # ---- 3. HYDRATION REMINDERS ----
    today = timezone.now().date()
    water_today = WaterLog.objects.filter(user=user, date=today).aggregate(t=Sum('amount_ml'))['t'] or 0
    target = profile.daily_water_target_ml
    remaining = max(target - water_today, 0)

    if remaining > 0:
        order += 1
        items.append({
            'category': 'hydration',
            'title': f'Drink {remaining}ml more water today',
            'description': f'Target: {target}ml • Consumed: {water_today}ml',
            'order': order,
        })
    else:
        order += 1
        items.append({
            'category': 'hydration',
            'title': 'Water target reached!',
            'description': f'You have consumed {water_today}ml out of {target}ml.',
            'order': order,
        })

    # ---- 4. HABIT REMINDERS ----
    active_habits = Habit.objects.filter(user=user, is_active=True)
    for habit in active_habits:
        completed = HabitCompletion.objects.filter(habit=habit, date=today).exists()
        if not completed:
            order += 1
            items.append({
                'category': 'habit',
                'title': habit.name,
                'description': habit.description or f'{habit.get_frequency_display()} habit',
                'order': order,
            })

    # ---- 5. ACTIVITY SUGGESTION ----
    goal = profile.fitness_goal
    activity_suggestions = {
        'general_fitness': 'Aim for 30 minutes of moderate activity today.',
        'weight_management': 'Try to get at least 10,000 steps today.',
        'muscle_building': 'Focus on your strength training routine.',
        'improved_stamina': 'Try 20 minutes of continuous cardio today.',
        'healthy_lifestyle': 'Take short walking breaks throughout the day.',
    }
    order += 1
    items.append({
        'category': 'activity',
        'title': 'Daily Activity Goal',
        'description': activity_suggestions.get(goal, 'Stay active today!'),
        'order': order,
    })

    return items
