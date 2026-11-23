from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import timedelta
from .models import WorkoutExercise, WorkoutLog
from .forms import WorkoutLogForm


@login_required
def exercise_list(request):
    """Browse exercises with search and filters."""
    exercises = WorkoutExercise.objects.all()

    # Search
    q = request.GET.get('q', '').strip()
    if q:
        exercises = exercises.filter(
            Q(name__icontains=q) | Q(description__icontains=q) | Q(target_muscle_group__icontains=q)
        )

    # Filters
    category = request.GET.get('category', '')
    difficulty = request.GET.get('difficulty', '')
    location = request.GET.get('location', '')
    equipment = request.GET.get('equipment', '')

    if category:
        exercises = exercises.filter(category=category)
    if difficulty:
        exercises = exercises.filter(difficulty=difficulty)
    if location:
        exercises = exercises.filter(suitable_location=location)
    if equipment:
        if equipment == 'none':
            exercises = exercises.filter(required_equipment__iexact='None')
        else:
            exercises = exercises.filter(required_equipment__icontains=equipment)

    paginator = Paginator(exercises, 12)
    page = request.GET.get('page')
    exercises = paginator.get_page(page)

    context = {
        'exercises': exercises,
        'q': q,
        'selected_category': category,
        'selected_difficulty': difficulty,
        'selected_location': location,
        'selected_equipment': equipment,
        'categories': WorkoutExercise.CATEGORY_CHOICES,
        'difficulties': WorkoutExercise.DIFFICULTY_CHOICES,
        'locations': WorkoutExercise.LOCATION_CHOICES,
    }
    return render(request, 'workouts/exercise_list.html', context)


@login_required
def workout_log_create(request):
    """Log a new workout."""
    if request.method == 'POST':
        form = WorkoutLogForm(request.POST)
        if form.is_valid():
            log = form.save(commit=False)
            log.user = request.user
            log.save()
            messages.success(request, 'Workout logged successfully!')
            return redirect('workouts:workout_history')
    else:
        form = WorkoutLogForm()
        # Pre-fill date with today
        form.fields['date'].initial = timezone.now().date()

    return render(request, 'workouts/workout_log_form.html', {'form': form, 'action': 'Log'})


@login_required
def workout_log_edit(request, pk):
    """Edit own workout log."""
    log = get_object_or_404(WorkoutLog, pk=pk, user=request.user)

    if request.method == 'POST':
        form = WorkoutLogForm(request.POST, instance=log)
        if form.is_valid():
            form.save()
            messages.success(request, 'Workout log updated!')
            return redirect('workouts:workout_history')
    else:
        form = WorkoutLogForm(instance=log)

    return render(request, 'workouts/workout_log_form.html', {'form': form, 'action': 'Update'})


@login_required
def workout_log_delete(request, pk):
    """Delete own workout log (POST only)."""
    log = get_object_or_404(WorkoutLog, pk=pk, user=request.user)

    if request.method == 'POST':
        log.delete()
        messages.success(request, 'Workout log deleted.')
        return redirect('workouts:workout_history')

    return redirect('workouts:workout_history')


@login_required
def workout_history(request):
    """View workout history with filters and pagination."""
    logs = WorkoutLog.objects.filter(user=request.user)

    # Date filters
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    if date_from:
        logs = logs.filter(date__gte=date_from)
    if date_to:
        logs = logs.filter(date__lte=date_to)

    paginator = Paginator(logs, 10)
    page = request.GET.get('page')
    logs = paginator.get_page(page)

    context = {
        'logs': logs,
        'date_from': date_from,
        'date_to': date_to,
    }
    return render(request, 'workouts/workout_history.html', context)


@login_required
def workout_summary(request):
    """Weekly workout summary statistics."""
    today = timezone.now().date()
    week_start = today - timedelta(days=today.weekday())

    week_logs = WorkoutLog.objects.filter(
        user=request.user,
        date__gte=week_start,
        date__lte=today,
        completed=True,
    )

    total_duration = week_logs.aggregate(total=Sum('duration_minutes'))['total'] or 0
    workout_count = week_logs.count()
    unique_exercises = week_logs.values('exercise__name').distinct().count()

    # Most common exercises this week
    common_exercises = (
        week_logs.values('exercise__name')
        .annotate(count=Count('id'))
        .order_by('-count')[:5]
    )

    context = {
        'total_duration': total_duration,
        'workout_count': workout_count,
        'unique_exercises': unique_exercises,
        'common_exercises': common_exercises,
        'week_start': week_start,
        'today': today,
    }
    return render(request, 'workouts/workout_summary.html', context)
