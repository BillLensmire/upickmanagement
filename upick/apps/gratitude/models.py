from __future__ import annotations

from django.conf import settings
from django.db import models
from django.utils import timezone


def _moment_photo_path(instance, filename):
    d = instance.moment.date
    return f'gratitude/moments/{d.year}/{d.month:02d}/{filename}'


class MomentCategory(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='moment_categories')
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'name')
        ordering = ['name']

    def __str__(self) -> str:
        return self.name


class MomentSubCategory(models.Model):
    category = models.ForeignKey(MomentCategory, on_delete=models.CASCADE, related_name='sub_categories')
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('category', 'name')
        ordering = ['name']

    def __str__(self) -> str:
        return f"{self.category.name} › {self.name}"


class GratitudeMoment(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='gratitude_moments')
    date = models.DateField(default=timezone.localdate)
    what_happened = models.TextField()
    why_thankful = models.TextField()
    bible_verse = models.CharField(max_length=200, blank=True)
    sub_categories = models.ManyToManyField(MomentSubCategory, blank=True, related_name='moments')
    used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self) -> str:
        return f"{self.date}: {self.what_happened[:60]}"


class MomentPhoto(models.Model):
    moment = models.ForeignKey(GratitudeMoment, on_delete=models.CASCADE, related_name='photos')
    file = models.ImageField(upload_to=_moment_photo_path)
    caption = models.CharField(max_length=200, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['uploaded_at']

    def __str__(self) -> str:
        return f"Photo for {self.moment}"


class PostIdea(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='post_ideas')
    theme = models.CharField(max_length=200)
    scripture = models.CharField(max_length=200, blank=True)
    notes = models.TextField(blank=True)
    used = models.BooleanField(default=False)
    source_moment = models.ForeignKey(
        GratitudeMoment,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='post_ideas',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        return self.theme


class GratitudePost(models.Model):
    PLATFORM_FB = 'FB'
    PLATFORM_X = 'X'
    PLATFORM_BOTH = 'BOTH'
    PLATFORM_CHOICES = [
        (PLATFORM_FB, 'Facebook'),
        (PLATFORM_X, 'X (Twitter)'),
        (PLATFORM_BOTH, 'Both'),
    ]

    STATUS_DRAFT = 'DRAFT'
    STATUS_SCHEDULED = 'SCHEDULED'
    STATUS_PUBLISHED = 'PUBLISHED'
    STATUS_FAILED = 'FAILED'
    STATUS_CHOICES = [
        (STATUS_DRAFT, 'Draft'),
        (STATUS_SCHEDULED, 'Scheduled'),
        (STATUS_PUBLISHED, 'Published'),
        (STATUS_FAILED, 'Failed'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='gratitude_posts')
    title = models.CharField(max_length=200)
    facebook_content = models.TextField(blank=True)
    x_content = models.CharField(max_length=280, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_DRAFT)
    platforms = models.CharField(max_length=4, choices=PLATFORM_CHOICES, default=PLATFORM_BOTH)
    scheduled_at = models.DateTimeField(null=True, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    idea = models.ForeignKey(
        PostIdea,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='posts',
    )
    attached_photos = models.ManyToManyField(
        MomentPhoto,
        blank=True,
        related_name='gratitude_posts',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"{self.title} [{self.get_status_display()}]"


class WeeklySession(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='weekly_sessions')
    week_start = models.DateField()
    notes = models.TextField(blank=True)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-week_start']
        unique_together = ('user', 'week_start')

    def __str__(self) -> str:
        return f"Session week of {self.week_start}"


class PublishLog(models.Model):
    post = models.ForeignKey(GratitudePost, on_delete=models.CASCADE, related_name='publish_logs')
    platform = models.CharField(max_length=4)
    success = models.BooleanField()
    response_text = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self) -> str:
        status = 'OK' if self.success else 'FAIL'
        return f"{self.post.title} | {self.platform} | {status} | {self.timestamp:%Y-%m-%d %H:%M}"
