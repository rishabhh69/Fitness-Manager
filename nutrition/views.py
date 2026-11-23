from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Sum
from django.utils import timezone
from .models import FoodItem, MealLog
from .forms import MealLogForm
from .utils import get_meal_recommendations


@login_required
def food_list(request):
    """Browse food items with search and filters."""
    foods = FoodItem.objects.all()

    q = request.GET.get('q', '').strip()
    if q:
        foods = foods.filter(Q(name__icontains=q))

    category = request.GET.get('category', '')
    dietary = request.GET.get('dietary', '')
    if category:
        foods = foods.filter(category=category)
    if dietary:
        foods = foods.filter(dietary_type=dietary)

    paginator = Paginator(foods, 15)
    page = request.GET.get('page')
    foods = paginator.get_page(page)

    context = {
        'foods': foods,
        'q': q,
        'selected_category': category,
        'selected_dietary': dietary,
        'categories': FoodItem.CATEGORY_CHOICES,
        'dietary_types': FoodItem.DIETARY_CHOICES,
    }
    return render(request, 'nutrition/food_list.html', context)


@login_required
def meal_log_create(request):
    """Log a meal."""
    if request.method == 'POST':
        form = MealLogForm(request.POST)
        if form.is_valid():
            log = form.save(commit=False)
            log.user = request.user
            log.save()
            messages.success(request, 'Meal logged successfully!')
            return redirect('nutrition:meal_history')
    else:
        form = MealLogForm()
        form.fields['date'].initial = timezone.now().date()
    return render(request, 'nutrition/meal_log_form.html', {'form': form, 'action': 'Log'})


@login_required
def meal_log_edit(request, pk):
    """Edit own meal log."""
    log = get_object_or_404(MealLog, pk=pk, user=request.user)
    if request.method == 'POST':
        form = MealLogForm(request.POST, instance=log)
        if form.is_valid():
            form.save()
            messages.success(request, 'Meal log updated!')
            return redirect('nutrition:meal_history')
    else:
        form = MealLogForm(instance=log)
    return render(request, 'nutrition/meal_log_form.html', {'form': form, 'action': 'Update'})


@login_required
def meal_log_delete(request, pk):
    """Delete own meal log (POST only)."""
    log = get_object_or_404(MealLog, pk=pk, user=request.user)
    if request.method == 'POST':
        log.delete()
        messages.success(request, 'Meal log deleted.')
    return redirect('nutrition:meal_history')


@login_required
def meal_history(request):
    """View meal history with daily totals."""
    logs = MealLog.objects.filter(user=request.user).select_related('food_item')

    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    if date_from:
        logs = logs.filter(date__gte=date_from)
    if date_to:
        logs = logs.filter(date__lte=date_to)

    # Calculate today's totals
    today = timezone.now().date()
    today_logs = MealLog.objects.filter(user=request.user, date=today).select_related('food_item')
    today_calories = sum(l.total_calories for l in today_logs)
    today_cost = sum(l.total_cost for l in today_logs)

    paginator = Paginator(logs, 10)
    page = request.GET.get('page')
    logs = paginator.get_page(page)

    context = {
        'logs': logs,
        'date_from': date_from,
        'date_to': date_to,
        'today_calories': today_calories,
        'today_cost': today_cost,
    }
    return render(request, 'nutrition/meal_history.html', context)


@login_required
def meal_recommendations_view(request):
    """Show budget-aware meal recommendations."""
    profile = request.user.profile
    data = get_meal_recommendations(profile)
    return render(request, 'nutrition/meal_recommendations.html', data)
