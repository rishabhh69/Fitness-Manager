from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from django.utils import timezone
from datetime import timedelta
from .models import WaterLog, SleepLog, ActivityLog
from .forms import WaterLogForm, SleepLogForm, ActivityLogForm


# ============ WATER TRACKING ============

@login_required
def water_tracker(request):
    """Main water tracking page."""
    today = timezone.now().date()
    profile = request.user.profile
    target = profile.daily_water_target_ml

    today_logs = WaterLog.objects.filter(user=request.user, date=today)
    total_today = today_logs.aggregate(total=Sum('amount_ml'))['total'] or 0
    remaining = max(target - total_today, 0)
    progress = min(round(total_today / target * 100), 100) if target > 0 else 0

    # Weekly data
    week_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_total = WaterLog.objects.filter(user=request.user, date=day).aggregate(t=Sum('amount_ml'))['t'] or 0
        week_data.append({'date': day, 'total': day_total})

    form = WaterLogForm(initial={'date': today, 'time': timezone.now().time()})

    context = {
        'today_logs': today_logs,
        'total_today': total_today,
        'target': target,
        'remaining': remaining,
        'progress': progress,
        'week_data': week_data,
        'form': form,
    }
    return render(request, 'tracking/water_tracker.html', context)


@login_required
def water_log_add(request):
    """Add water entry."""
    if request.method == 'POST':
        form = WaterLogForm(request.POST)
        if form.is_valid():
            log = form.save(commit=False)
            log.user = request.user
            log.save()
            messages.success(request, f'{log.amount_ml}ml logged!')
    return redirect('tracking:water_tracker')


@login_required
def water_log_delete(request, pk):
    """Delete water entry."""
    log = get_object_or_404(WaterLog, pk=pk, user=request.user)
    if request.method == 'POST':
        log.delete()
        messages.success(request, 'Entry deleted.')
    return redirect('tracking:water_tracker')


# ============ SLEEP TRACKING ============

@login_required
def sleep_tracker(request):
    """Main sleep tracking page."""
    logs = SleepLog.objects.filter(user=request.user)[:10]
    target = float(request.user.profile.preferred_sleep_hours)

    # Weekly average
    today = timezone.now().date()
    week_ago = today - timedelta(days=6)
    week_logs = SleepLog.objects.filter(user=request.user, sleep_time__date__gte=week_ago)
    if week_logs.exists():
        avg_sleep = round(sum(l.duration_hours for l in week_logs) / week_logs.count(), 1)
    else:
        avg_sleep = 0

    context = {
        'logs': logs,
        'target': target,
        'avg_sleep': avg_sleep,
    }
    return render(request, 'tracking/sleep_tracker.html', context)


@login_required
def sleep_log_add(request):
    """Add sleep record."""
    if request.method == 'POST':
        form = SleepLogForm(request.POST)
        if form.is_valid():
            log = form.save(commit=False)
            log.user = request.user
            log.save()
            messages.success(request, 'Sleep recorded!')
            return redirect('tracking:sleep_tracker')
    else:
        form = SleepLogForm()
    return render(request, 'tracking/sleep_log_form.html', {'form': form, 'action': 'Add'})


@login_required
def sleep_log_edit(request, pk):
    """Edit sleep record."""
    log = get_object_or_404(SleepLog, pk=pk, user=request.user)
    if request.method == 'POST':
        form = SleepLogForm(request.POST, instance=log)
        if form.is_valid():
            form.save()
            messages.success(request, 'Sleep record updated!')
            return redirect('tracking:sleep_tracker')
    else:
        form = SleepLogForm(instance=log)
    return render(request, 'tracking/sleep_log_form.html', {'form': form, 'action': 'Update'})


@login_required
def sleep_log_delete(request, pk):
    """Delete sleep record."""
    log = get_object_or_404(SleepLog, pk=pk, user=request.user)
    if request.method == 'POST':
        log.delete()
        messages.success(request, 'Sleep record deleted.')
    return redirect('tracking:sleep_tracker')


# ============ ACTIVITY TRACKING ============

@login_required
def activity_tracker(request):
    """Main activity tracking page."""
    today = timezone.now().date()
    today_logs = ActivityLog.objects.filter(user=request.user, date=today)
    today_steps = today_logs.aggregate(s=Sum('steps'))['s'] or 0
    today_active = sum(l.total_active_minutes for l in today_logs)

    # Weekly summary
    week_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_logs = ActivityLog.objects.filter(user=request.user, date=day)
        day_steps = day_logs.aggregate(s=Sum('steps'))['s'] or 0
        day_active = sum(l.total_active_minutes for l in day_logs)
        week_data.append({'date': day, 'steps': day_steps, 'active_minutes': day_active})

    recent_logs = ActivityLog.objects.filter(user=request.user)[:10]

    context = {
        'today_steps': today_steps,
        'today_active': today_active,
        'week_data': week_data,
        'recent_logs': recent_logs,
    }
    return render(request, 'tracking/activity_tracker.html', context)


@login_required
def activity_log_add(request):
    """Add activity record."""
    if request.method == 'POST':
        form = ActivityLogForm(request.POST)
        if form.is_valid():
            log = form.save(commit=False)
            log.user = request.user
            log.save()
            messages.success(request, 'Activity recorded!')
            return redirect('tracking:activity_tracker')
    else:
        form = ActivityLogForm(initial={'date': timezone.now().date()})
    return render(request, 'tracking/activity_log_form.html', {'form': form, 'action': 'Add'})


@login_required
def activity_log_edit(request, pk):
    """Edit activity record."""
    log = get_object_or_404(ActivityLog, pk=pk, user=request.user)
    if request.method == 'POST':
        form = ActivityLogForm(request.POST, instance=log)
        if form.is_valid():
            form.save()
            messages.success(request, 'Activity updated!')
            return redirect('tracking:activity_tracker')
    else:
        form = ActivityLogForm(instance=log)
    return render(request, 'tracking/activity_log_form.html', {'form': form, 'action': 'Update'})


@login_required
def activity_log_delete(request, pk):
    """Delete activity record."""
    log = get_object_or_404(ActivityLog, pk=pk, user=request.user)
    if request.method == 'POST':
        log.delete()
        messages.success(request, 'Activity deleted.')
    return redirect('tracking:activity_tracker')
