import json
import logging
from django.views import View
from django.http import JsonResponse
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.conf import settings

from .models import PushSubscription

logger = logging.getLogger(__name__)


class VapidPublicKeyView(LoginRequiredMixin, View):
    """Return the VAPID public key so the client can subscribe to push."""

    def get(self, request, *args, **kwargs):
        public_key = getattr(settings, 'VAPID_PUBLIC_KEY', '')
        return JsonResponse({'public_key': public_key})


class PushSubscribeView(LoginRequiredMixin, View):
    """Save or update a Web Push subscription for the authenticated user."""

    def post(self, request, *args, **kwargs):
        try:
            data = json.loads(request.body)
        except (json.JSONDecodeError, UnicodeDecodeError):
            return JsonResponse({'error': 'Invalid JSON'}, status=400)

        endpoint = data.get('endpoint', '').strip()
        p256dh = data.get('p256dh', '').strip()
        auth = data.get('auth', '').strip()

        if not endpoint or not p256dh or not auth:
            return JsonResponse({'error': 'Missing required fields: endpoint, p256dh, auth'}, status=400)

        user_agent = request.META.get('HTTP_USER_AGENT', '')[:512]

        sub, created = PushSubscription.objects.update_or_create(
            endpoint=endpoint,
            defaults={
                'user': request.user,
                'p256dh': p256dh,
                'auth': auth,
                'user_agent': user_agent,
                'is_active': True,
            },
        )

        action = 'created' if created else 'updated'
        logger.info(f"Push subscription {action} for user {request.user.username} (id={sub.id})")
        return JsonResponse({'status': 'ok', 'id': sub.id, 'action': action})


class PushUnsubscribeView(LoginRequiredMixin, View):
    """Deactivate a Web Push subscription."""

    def post(self, request, *args, **kwargs):
        try:
            data = json.loads(request.body)
        except (json.JSONDecodeError, UnicodeDecodeError):
            return JsonResponse({'error': 'Invalid JSON'}, status=400)

        endpoint = data.get('endpoint', '').strip()
        if not endpoint:
            return JsonResponse({'error': 'Missing endpoint'}, status=400)

        updated = PushSubscription.objects.filter(
            user=request.user,
            endpoint=endpoint,
        ).update(is_active=False)

        logger.info(f"Push unsubscribe: {updated} subscription(s) deactivated for user {request.user.username}")
        return JsonResponse({'status': 'ok', 'deactivated': updated})


class PushStatusView(LoginRequiredMixin, View):
    """Return whether the current user has an active push subscription."""

    def get(self, request, *args, **kwargs):
        has_subscription = PushSubscription.objects.filter(
            user=request.user,
            is_active=True,
        ).exists()
        return JsonResponse({'subscribed': has_subscription})


class NotificationSettingsView(LoginRequiredMixin, View):
    """User-facing page to manage push notification subscriptions."""

    template_name = 'pwa/notification_settings.html'

    def get(self, request, *args, **kwargs):
        from django.shortcuts import render
        from django.conf import settings as django_settings

        subscriptions = PushSubscription.objects.filter(
            user=request.user,
            is_active=True,
        ).order_by('-created_at')

        vapid_public_key = getattr(django_settings, 'VAPID_PUBLIC_KEY', '')

        context = {
            'subscriptions': subscriptions,
            'vapid_public_key': vapid_public_key,
            'push_supported': bool(vapid_public_key),
            'page_app': 'pwa',
            'page_name': 'notification_settings',
            'page_action': 'view',
        }
        return render(request, self.template_name, context)

    def post(self, request, *args, **kwargs):
        """Handle unsubscribe-all from the settings page."""
        from django.shortcuts import redirect
        from django.contrib import messages as django_messages

        PushSubscription.objects.filter(user=request.user).update(is_active=False)
        django_messages.success(request, 'All push notification subscriptions have been disabled.')
        return redirect('pwa:notification_settings')
