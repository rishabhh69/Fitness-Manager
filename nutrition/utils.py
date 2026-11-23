from .models import FoodItem


def get_meal_recommendations(user_profile):
    """
    Budget-aware meal recommendation engine.

    How it works:
    1. Gets user's dietary preference and monthly food budget.
    2. Calculates daily budget = monthly_budget / 30.
    3. Filters foods compatible with the user's dietary preference.
    4. For each meal type, suggests 2-3 affordable options sorted by cost.
    5. Returns a dict with meal suggestions and estimated daily cost.

    Dietary compatibility rules:
    - Vegetarian users: can eat vegetarian + vegan foods
    - Vegan users: can only eat vegan foods
    - Eggetarian users: can eat vegetarian + vegan + eggetarian foods
    - Non-vegetarian users: can eat all foods
    """
    daily_budget = float(user_profile.monthly_food_budget) / 30

    # Determine compatible dietary types
    pref = user_profile.dietary_preference
    if pref == 'vegan':
        allowed_types = ['vegan']
    elif pref == 'vegetarian':
        allowed_types = ['vegetarian', 'vegan']
    elif pref == 'eggetarian':
        allowed_types = ['vegetarian', 'vegan', 'eggetarian']
    else:  # non_vegetarian
        allowed_types = ['vegetarian', 'non_vegetarian', 'vegan', 'eggetarian']

    compatible_foods = FoodItem.objects.filter(dietary_type__in=allowed_types).order_by('estimated_serving_cost')

    meal_types = {
        'breakfast': ['grains', 'dairy', 'fruits'],
        'lunch': ['grains', 'proteins', 'vegetables', 'legumes'],
        'dinner': ['grains', 'proteins', 'vegetables', 'legumes'],
        'snack': ['fruits', 'snacks', 'beverages', 'dairy'],
    }

    recommendations = {}
    total_estimated_cost = 0

    for meal, preferred_categories in meal_types.items():
        # Get foods in preferred categories, sorted by cost
        meal_foods = compatible_foods.filter(category__in=preferred_categories)[:3]
        if not meal_foods.exists():
            meal_foods = compatible_foods[:2]

        recommendations[meal] = list(meal_foods)
        if meal_foods:
            # Estimate cost using cheapest option
            total_estimated_cost += float(meal_foods[0].estimated_serving_cost)

    return {
        'recommendations': recommendations,
        'daily_budget': round(daily_budget, 2),
        'estimated_daily_cost': round(total_estimated_cost, 2),
        'dietary_preference': user_profile.get_dietary_preference_display(),
    }
