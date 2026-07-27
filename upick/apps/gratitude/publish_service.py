from __future__ import annotations

import io
import logging
import os

import requests
from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)

MAX_FB_IMAGE_BYTES = 10 * 1024 * 1024   # 10 MB
MAX_X_IMAGE_BYTES = 5 * 1024 * 1024     # 5 MB


def _resize_image(path: str, max_bytes: int) -> bytes:
    """Return image bytes, resizing down if the file exceeds max_bytes."""
    try:
        from PIL import Image
        size = os.path.getsize(path)
        with open(path, 'rb') as f:
            data = f.read()
        if size <= max_bytes:
            return data
        img = Image.open(io.BytesIO(data))
        quality = 85
        buf = io.BytesIO()
        while quality >= 40:
            buf = io.BytesIO()
            img.save(buf, format='JPEG', quality=quality)
            if buf.tell() <= max_bytes:
                break
            quality -= 10
        return buf.getvalue()
    except Exception as exc:
        logger.warning("Image resize failed for %s: %s", path, exc)
        with open(path, 'rb') as f:
            return f.read()


def publish_to_facebook(post) -> tuple[bool, str]:
    """Publish a GratitudePost to Facebook. Returns (success, message)."""
    page_id = getattr(settings, 'FACEBOOK_PAGE_ID', '')
    token = getattr(settings, 'FACEBOOK_PAGE_ACCESS_TOKEN', '')
    if not page_id or not token:
        return False, 'Facebook credentials not configured.'

    message = post.facebook_content
    media_items = list(post.attached_photos.all())

    try:
        if media_items:
            media = media_items[0]
            img_bytes = _resize_image(media.file.path, MAX_FB_IMAGE_BYTES)
            url = f'https://graph.facebook.com/v19.0/{page_id}/photos'
            resp = requests.post(
                url,
                data={'message': message, 'access_token': token},
                files={'source': ('photo.jpg', img_bytes, 'image/jpeg')},
                timeout=30,
            )
        else:
            url = f'https://graph.facebook.com/v19.0/{page_id}/feed'
            resp = requests.post(
                url,
                data={'message': message, 'access_token': token},
                timeout=30,
            )
        if resp.ok:
            return True, resp.text
        return False, f"HTTP {resp.status_code}: {resp.text}"
    except Exception as exc:
        return False, str(exc)


def publish_to_x(post) -> tuple[bool, str]:
    """Publish a GratitudePost to X (Twitter). Returns (success, message)."""
    api_key = getattr(settings, 'X_API_KEY', '')
    api_secret = getattr(settings, 'X_API_KEY_SECRET', '')
    access_token = getattr(settings, 'X_ACCESS_TOKEN', '')
    access_secret = getattr(settings, 'X_ACCESS_TOKEN_SECRET', '')
    if not all([api_key, api_secret, access_token, access_secret]):
        return False, 'X API credentials not configured.'

    try:
        import tweepy
        client = tweepy.Client(
            consumer_key=api_key,
            consumer_secret=api_secret,
            access_token=access_token,
            access_token_secret=access_secret,
        )
        media_ids = []
        media_items = list(post.attached_photos.all())
        if media_items:
            auth = tweepy.OAuth1UserHandler(api_key, api_secret, access_token, access_secret)
            api_v1 = tweepy.API(auth)
            media = media_items[0]
            img_bytes = _resize_image(media.file.path, MAX_X_IMAGE_BYTES)
            upload = api_v1.media_upload(filename='photo.jpg', file=io.BytesIO(img_bytes))
            media_ids.append(upload.media_id)

        kwargs = {'text': post.x_content}
        if media_ids:
            kwargs['media_ids'] = media_ids
        resp = client.create_tweet(**kwargs)
        return True, str(resp.data)
    except Exception as exc:
        return False, str(exc)


def _send_failure_email(post, platform: str, error: str) -> None:
    site_url = getattr(settings, 'SITE_URL', 'http://localhost:8010')
    subject = f'[Gratitude Post FAILED] {post.title} on {platform}'
    body = (
        f'Your gratitude post "{post.title}" failed to publish to {platform}.\n\n'
        f'Error: {error}\n\n'
        f'Retry it here: {site_url}/gratitude/posts/{post.pk}/\n'
    )
    try:
        send_mail(
            subject,
            body,
            settings.DEFAULT_FROM_EMAIL,
            [post.user.email],
            fail_silently=True,
        )
    except Exception as exc:
        logger.warning("Failed to send failure email: %s", exc)


def publish(post) -> dict:
    """Publish post to all configured platforms. Returns {platform: (success, msg)}."""
    from .models import PublishLog
    from django.utils import timezone

    results = {}
    platforms = [post.platforms] if post.platforms != 'BOTH' else ['FB', 'X']

    for platform in platforms:
        if platform == 'FB':
            success, msg = publish_to_facebook(post)
        else:
            success, msg = publish_to_x(post)

        PublishLog.objects.create(post=post, platform=platform, success=success, response_text=msg[:2000])
        results[platform] = (success, msg)

        if not success:
            logger.error("Publish failed [%s] post=%s: %s", platform, post.pk, msg)
            _send_failure_email(post, platform, msg)

    all_ok = all(s for s, _ in results.values())
    post.status = 'PUBLISHED' if all_ok else 'FAILED'
    post.published_at = timezone.now() if all_ok else None
    post.save(update_fields=['status', 'published_at', 'updated_at'])
    return results
