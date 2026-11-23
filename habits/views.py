from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from .models import Habit, HabitCompletion
from .forms import HabitForm


def _get_streak(habit):
    """Calculate current streak: consecutive days completed going backwards from today."""
    today = timezone.now().date()
    streak = 0
    day = today
    while True:
        if HabitCompletion.objects.filter(habit=habit, date=day).exists():
            streak += 1
            day -= timedelta(days=1)
        else:
            break
    return streak


@login_required
def habit_list(request):
    """Show user's active habits with today's status and streaks."""
    habits = Habit.objects.filter(user=request.user, is_active=True)
    today = timezone.now().date()

    habit_data = []
    for habit in habits:
        completed_today = HabitCompletion.objects.filter(habit=habit, date=today).exists()
        streak = _get_streak(habit)
        # Completion rate: completions in last 7 days
        week_ago = today - timedelta(days=6)
        completions_week = HabitCompletion.objects.filter(habit=habit, date__gte=week_ago, date__lte=today).count()
        completion_rate = round(completions_week / 7 * 100)

        habit_data.append({
            'habit': habit,
            'completed_today': completed_today,
            'streak': streak,
            'completion_rate': completion_rate,
        })

    return render(request, 'habits/habit_list.html', {'habit_data': habit_data, 'today': today})


@login_required
def habit_create(request):
    """Create a new habit."""
    if request.method == 'POST':
        form = HabitForm(request.POST)
        if form.is_valid():
            habit = form.save(commit=False)
            habit.user = request.user
            habit.save()
            messages.success(request, f'Habit "{habit.name}" created!')
            return redirect('habits:habit_list')
    else:
        form = HabitForm()
    return render(request, 'habits/habit_form.html', {'form': form, 'action': 'Create'})


@login_required
def habit_edit(request, pk):
    """Edit own habit."""
    habit = get_object_or_404(Habit, pk=pk, user=request.user)
    if request.method == 'POST':
        form = HabitForm(request.POST, instance=habit)
        if form.is_valid():
            form.save()
            messages.success(request, 'Habit updated!')
            return redirect('habits:habit_list')
    else:
        form = HabitForm(instance=habit)
    return render(request, 'habits/habit_form.html', {'form': form, 'action': 'Update'})


@login_required
def habit_delete(request, pk):
    """Delete own habit (POST only)."""
    habit = get_object_or_404(Habit, pk=pk, user=request.user)
    if request.method == 'POST':
        habit.delete()
        messages.success(request, 'Habit deleted.')
    return redirect('habits:habit_list')


@login_required
def habit_toggle_completion(request, pk):
    """Toggle today's completion for a habit (POST only)."""
    habit = get_object_or_404(Habit, pk=pk, user=request.user)
    if request.method == 'POST':
        today = timezone.now().date()
        completion, created = HabitCompletion.objects.get_or_create(habit=habit, date=today)
        if not created:
            completion.delete()
            messages.info(request, f'"{habit.name}" marked as incomplete.')
        else:
            messages.success(request, f'"{habit.name}" completed!')
    return redirect('habits:habit_list')


@login_required
def habit_history(request, pk):
    """View completion history for a habit."""
    habit = get_object_or_404(Habit, pk=pk, user=request.user)
    completions = HabitCompletion.objects.filter(habit=habit)[:30]
    streak = _get_streak(habit)
    total_completions = HabitCompletion.objects.filter(habit=habit).count()

    return render(request, 'habits/habit_history.html', {
        'habit': habit,
        'completions': completions,
        'streak': streak,
        'total_completions': total_completions,
    })
