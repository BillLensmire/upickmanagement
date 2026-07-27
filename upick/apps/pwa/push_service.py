import json
import logging
import base64
from django.conf import settings

logger = logging.getLogger(__name__)


def _get_webpush():
    try:
        from pywebpush import webpush, WebPushException
        return webpush, WebPushException
    except ImportError:
        logger.warning("pywebpush is not installed. Push notifications will not be sent.")
        return None, None


def _load_vapid_private_key():
    """
    Load VAPID private key from settings.
    Accepts either:
      - PEM string (starts with -----BEGIN)
      - Base64-encoded DER bytes (single-line, no headers)
    Returns a py_vapid-compatible private key object or the raw string for pywebpush.
    """
    raw = getattr(settings, 'VAPID_PRIVATE_KEY', '').strip()
    if not raw:
        return None
    if raw.startswith('-----BEGIN'):
        return raw
    # Assume base64-encoded DER — decode and rebuild PEM
    try:
        der_bytes = base64.b64decode(raw + '==')  # pad safely
        pem = (
            b'-----BEGIN PRIVATE KEY-----\n'
            + base64.encodebytes(der_bytes)
            + b'-----END PRIVATE KEY-----\n'
        )
        return pem.decode('utf-8')
    except Exception as e:
        logger.error(f"Failed to decode VAPID_PRIVATE_KEY: {e}")
        return raw


class PushService:
    """Sends Web Push notifications to subscribed users."""

    @classmethod
    def send(cls, user, title, body, url='/home/', tag=None, require_interaction=False, actions=None):
        """
        Send a push notification to all active subscriptions for the given user.

        Args:
            user: Django User instance
            title: Notification title string
            body: Notification body string
            url: URL to open when notification is clicked
            tag: Optional notification tag (collapses duplicate notifications)
            require_interaction: Whether the notification requires user interaction
            actions: Optional list of action dicts [{action, title}]
        """
        from .models import PushSubscription

        webpush, WebPushException = _get_webpush()
        if webpush is None:
            return 0

        vapid_private_key = _load_vapid_private_key()
        vapid_claims_email = getattr(settings, 'VAPID_CLAIMS_EMAIL', 'mailto:admin@example.com')

        if not vapid_private_key:
            logger.error("VAPID_PRIVATE_KEY not configured. Cannot send push notifications.")
            return 0

        subscriptions = PushSubscription.objects.filter(user=user, is_active=True)
        payload = {
            'title': title,
            'body': body,
            'url': url,
            'icon': '/static/img/icons/icon-192x192.png',
            'badge': '/static/img/icons/icon-96x96.png',
            'tag': tag or 'upick-notification',
            'requireInteraction': require_interaction,
        }
        if actions:
            payload['actions'] = actions

        sent = 0
        for sub in subscriptions:
            try:
                webpush(
                    subscription_info={
                        'endpoint': sub.endpoint,
                        'keys': {
                            'p256dh': sub.p256dh,
                            'auth': sub.auth,
                        },
                    },
                    data=json.dumps(payload),
                    vapid_private_key=vapid_private_key,
                    vapid_claims={
                        'sub': vapid_claims_email,
                    },
                )
                sent += 1
            except WebPushException as e:
                logger.error(f"WebPush failed for subscription {sub.id} (user {user.username}): {e}")
                # Subscription is gone — deactivate it
                if e.response is not None and e.response.status_code in (404, 410):
                    sub.is_active = False
                    sub.save(update_fields=['is_active'])
            except Exception as e:
                logger.error(f"Unexpected push error for subscription {sub.id}: {e}")

        logger.info(f"Sent {sent}/{subscriptions.count()} push notifications to user {user.username}")
        return sent

    @classmethod
    def send_to_all_staff(cls, title, body, url='/home/', **kwargs):
        """Broadcast a push notification to all staff users with active subscriptions."""
        from django.contrib.auth.models import User
        from .models import PushSubscription

        users_with_subs = User.objects.filter(
            push_subscriptions__is_active=True,
            is_staff=True,
        ).distinct()

        total = 0
        for user in users_with_subs:
            total += cls.send(user, title, body, url, **kwargs)
        return total
