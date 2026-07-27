from __future__ import annotations

import mimetypes
from datetime import date

from django.conf import settings
from django.db import models
from django.utils import timezone
from apps.common.utils import get_photo_user_dir


def get_media_upload_path(instance, filename):
    return get_photo_user_dir('socialcapture/{}-{}-{}/'.format(instance.daily.date.year, instance.daily.date.month, instance.daily.date.day),filename)

class DailyNote(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="social_days")
    date = models.DateField(default=timezone.localdate)
    notes = models.TextField(blank=True)
    is_gratitude = models.BooleanField(default=False)
    gratitude_theme = models.CharField(max_length=100, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "date")
        ordering = ["-date", "-created_at"]
        indexes = [
            models.Index(fields=["user", "date"]),
        ]

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.user} - {self.date.isoformat()}"

    @property
    def media_count(self) -> int:
        return self.media_items.count()


class MediaItem(models.Model):
    TYPE_IMAGE = "image"
    TYPE_VIDEO = "video"
    TYPE_CHOICES = (
        (TYPE_IMAGE, "Image"),
        (TYPE_VIDEO, "Video"),
    )

    daily = models.ForeignKey(DailyNote, on_delete=models.CASCADE, related_name="media_items")
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="uploaded_media")
    file = models.FileField(upload_to=get_media_upload_path)
    media_type = models.CharField(max_length=10, choices=TYPE_CHOICES, editable=False)
    caption = models.CharField(max_length=255, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["daily", "created_at"]),
        ]

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.media_type}: {self.file.name} ({self.daily.date})"

    def save(self, *args, **kwargs):
        # Infer media type from filename when possible
        if self.file and not self.media_type:
            mime, _ = mimetypes.guess_type(self.file.name)
            if mime and mime.startswith("video"):
                self.media_type = self.TYPE_VIDEO
            else:
                self.media_type = self.TYPE_IMAGE
        return super().save(*args, **kwargs)
