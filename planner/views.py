from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import DailyPlan, PlanItem
from .engine import generate_plan_items
from notifications.utils import create_notification


@login_required
def daily_plan(request):
    """View today's plan or prompt to generate one."""
    today = timezone.now().date()
    plan = DailyPlan.objects.filter(user=request.user, date=today).first()

    if plan:
        items = plan.items.all()
    else:
        items = None

    return render(request, 'planner/daily_plan.html', {'plan': plan, 'items': items, 'today': today})


@login_required
def generate_plan(request):
    """Generate or regenerate today's plan."""
    if request.method == 'POST':
        today = timezone.now().date()

        # Delete existing plan for today if regenerating
        DailyPlan.objects.filter(user=request.user, date=today).delete()

        plan = DailyPlan.objects.create(user=request.user, date=today)
        plan_items = generate_plan_items(request.user)

        for item_data in plan_items:
            PlanItem.objects.create(plan=plan, **item_data)

        # Create notification
        create_notification(
            request.user,
            'Daily Plan Generated',
            f'Your plan for {today.strftime("%d %b %Y")} is ready!',
            notification_type='plan'
        )

        messages.success(request, 'Daily plan generated!')
    return redirect('planner:daily_plan')


@login_required
def plan_item_toggle(request, pk):
    """Mark a plan item as completed or skipped."""
    item = get_object_or_404(PlanItem, pk=pk, plan__user=request.user)
    if request.method == 'POST':
        action = request.POST.get('action', 'complete')
        if action == 'complete':
            item.completed = not item.completed
            item.skipped = False
        elif action == 'skip':
            item.skipped = not item.skipped
            item.completed = False
        item.save()
    return redirect('planner:daily_plan')


@login_required
def plan_history(request):
    """View past plans."""
    plans = DailyPlan.objects.filter(user=request.user)[:14]
    return render(request, 'planner/plan_history.html', {'plans': plans})
