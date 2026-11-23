from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import render
from .models import Notification


@login_required
def notification_list(request):
    """List user's notifications, unread first."""
    notifs = Notification.objects.filter(user=request.user)
    paginator = Paginator(notifs, 15)
    page = request.GET.get('page')
    notifs = paginator.get_page(page)
    return render(request, 'notifications/notification_list.html', {'notifications': notifs})


@login_required
def notification_mark_read(request, pk):
    """Mark a notification as read."""
    notif = get_object_or_404(Notification, pk=pk, user=request.user)
    if request.method == 'POST':
        notif.is_read = True
        notif.save()
    return redirect('notifications:notification_list')


@login_required
def notification_mark_all_read(request):
    """Mark all notifications as read."""
    if request.method == 'POST':
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        messages.success(request, 'All notifications marked as read.')
    return redirect('notifications:notification_list')


@login_required
def notification_delete(request, pk):
    """Delete a notification."""
    notif = get_object_or_404(Notification, pk=pk, user=request.user)
    if request.method == 'POST':
        notif.delete()
        messages.success(request, 'Notification deleted.')
    return redirect('notifications:notification_list')
