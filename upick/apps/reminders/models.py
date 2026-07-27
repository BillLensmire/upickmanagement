from django.db import models
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.conf import settings
from django.contrib.auth.models import Group
from django.utils.translation import gettext_lazy as _

class TimeZoneAwareDateTimeField(models.DateTimeField):
    """Custom DateTimeField that ensures timezone-aware datetimes"""
    
    def pre_save(self, model_instance, add):
        value = super().pre_save(model_instance, add)
        if value and timezone.is_naive(value):
            value = timezone.make_aware(value)
            setattr(model_instance, self.attname, value)
        return value

class RepeatOptions(models.TextChoices):
    NONE = 'none', _('None')
    DAILY = 'daily', _('Daily')
    EVERY_OTHER_DAY = 'every_other_day', _('Every Other Day')
    EVERY_THIRD_DAY = 'every_third_day', _('Every Third Day')
    EVERY_TENTH_DAY = 'every_tenth_day', _('Every Tenth Day')
    WEEKLY = 'weekly', _('Weekly')
    BI_WEEKLY = 'bi_weekly', _('Bi-Weekly')
    WEEKDAYS = 'weekdays', _('Weekdays')
    WEEKENDS = 'weekends', _('Weekends')
    MONTHLY = 'monthly', _('Monthly')
    YEARLY = 'yearly', _('Yearly')
    FIRST_SUNDAY_OF_MONTH = 'first_sunday_of_month', _('First Sunday of Month')
    FIRST_MONDAY_OF_MONTH = 'first_monday_of_month', _('First Monday of Month')
    FIRST_TUESDAY_OF_MONTH = 'first_tuesday_of_month', _('First Tuesday of Month')
    FIRST_WEDNESDAY_OF_MONTH = 'first_wednesday_of_month', _('First Wednesday of Month')
    FIRST_THURSDAY_OF_MONTH = 'first_thursday_of_month', _('First Thursday of Month')
    FIRST_FRIDAY_OF_MONTH = 'first_friday_of_month', _('First Friday of Month')
    FIRST_SATURDAY_OF_MONTH = 'first_saturday_of_month', _('First Saturday of Month')
    SECOND_SUNDAY_OF_MONTH = 'second_sunday_of_month', _('Second Sunday of Month')
    SECOND_MONDAY_OF_MONTH = 'second_monday_of_month', _('Second Monday of Month')
    SECOND_TUESDAY_OF_MONTH = 'second_tuesday_of_month', _('Second Tuesday of Month')
    SECOND_WEDNESDAY_OF_MONTH = 'second_wednesday_of_month', _('Second Wednesday of Month')
    SECOND_THURSDAY_OF_MONTH = 'second_thursday_of_month', _('Second Thursday of Month')
    SECOND_FRIDAY_OF_MONTH = 'second_friday_of_month', _('Second Friday of Month')
    SECOND_SATURDAY_OF_MONTH = 'second_saturday_of_month', _('Second Saturday of Month')
    THIRD_SUNDAY_OF_MONTH = 'third_sunday_of_month', _('Third Sunday of Month')
    THIRD_MONDAY_OF_MONTH = 'third_monday_of_month', _('Third Monday of Month')
    THIRD_TUESDAY_OF_MONTH = 'third_tuesday_of_month', _('Third Tuesday of Month')
    THIRD_WEDNESDAY_OF_MONTH = 'third_wednesday_of_month', _('Third Wednesday of Month')
    THIRD_THURSDAY_OF_MONTH = 'third_thursday_of_month', _('Third Thursday of Month')
    THIRD_FRIDAY_OF_MONTH = 'third_friday_of_month', _('Third Friday of Month')
    THIRD_SATURDAY_OF_MONTH = 'third_saturday_of_month', _('Third Saturday of Month')
    FOURTH_SUNDAY_OF_MONTH = 'fourth_sunday_of_month', _('Fourth Sunday of Month')
    FOURTH_MONDAY_OF_MONTH = 'fourth_monday_of_month', _('Fourth Monday of Month')
    FOURTH_TUESDAY_OF_MONTH = 'fourth_tuesday_of_month', _('Fourth Tuesday of Month')
    FOURTH_WEDNESDAY_OF_MONTH = 'fourth_wednesday_of_month', _('Fourth Wednesday of Month')
    FOURTH_THURSDAY_OF_MONTH = 'fourth_thursday_of_month', _('Fourth Thursday of Month')
    FOURTH_FRIDAY_OF_MONTH = 'fourth_friday_of_month', _('Fourth Friday of Month')
    FOURTH_SATURDAY_OF_MONTH = 'fourth_saturday_of_month', _('Fourth Saturday of Month')

class Reminder(models.Model): 
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_reminders',
        null=True,  # Temporarily allow null for migration
    )
    group = models.ForeignKey(
       Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this reminder belongs to'
    )
    title = models.CharField(
        max_length=50,
        help_text='Title of the reminder'
    )
    notes = models.CharField(
        max_length=50,
        blank=True,
        help_text='Notes for the reminder'
    )
    due_date = models.DateField(
        null=True,
        blank=True,
        help_text='Due date of the reminder'
    )
    due_time = models.TimeField(
        null=True,
        blank=True,
        help_text='Due time of the reminder'
    )
    completed = models.BooleanField(
        default=False,
        help_text='Whether the reminder is completed'
    )
    created_at = TimeZoneAwareDateTimeField(
        default=timezone.now)
    updated_at = TimeZoneAwareDateTimeField(
        auto_now=True)
    priority = models.IntegerField(
        choices=[
            (0, 'None'),
            (1, 'High'),
            (2, 'Medium'),
            (3, 'Low')
        ],
        default=0
    )
    
    repeat = models.CharField(
        max_length=30,
        choices=RepeatOptions.choices,
        default=RepeatOptions.NONE
    )
    
    # Notification fields
    notify_2_hours_before = models.BooleanField(
        default=False,
        help_text='Send notification 2 hours before reminder is due'
    )
    notify_1_hour_before = models.BooleanField(
        default=False,
        help_text='Send notification 1 hour before reminder is due'
    )
    notify_15_minutes_before = models.BooleanField(
        default=False,
        help_text='Send notification 15 minutes before reminder is due'
    )
    
    # Additional fields for calendar import data
    description = models.TextField(
        blank=True,
        help_text='Full description from calendar event or additional details'
    )
    location_url = models.URLField(
        blank=True,
        help_text='URL for event location or related resource'
    )
    
    def get_repeat_display(self):
        repeat_label = dict(RepeatOptions.choices).get(self.repeat, 'None')
        return repeat_label

    class Meta:
        ordering = ['due_date', 'due_time', 'priority', '-created_at']

    def __str__(self):
        return self.title

    def is_overdue(self):
        if self.due_date and not self.completed:
            return timezone.localtime(timezone.now()).date() > self.due_date
        return False

    # functions needed to show on reminders page
    def class_type(self):
        return "reminders"
    
    @staticmethod
    def get_available_users(user):
        """Get all users that share any group with the given user."""
        if not user.is_authenticated:
            return get_user_model().objects.none()
        
        # Get all groups the user belongs to
        user_groups = user.groups.all()
        # Get all users that belong to any of these groups
        available_users = get_user_model().objects.filter(groups__in=user_groups).distinct()
        return available_users


class NotificationStatus(models.TextChoices):
    PENDING = 'pending', _('Pending')
    SENT = 'sent', _('Sent')
    FAILED = 'failed', _('Failed')
    CANCELLED = 'cancelled', _('Cancelled')


class NotificationType(models.TextChoices):
    TWO_HOURS_BEFORE = '2hours', _('2 Hours Before')
    ONE_HOUR_BEFORE = '1hour', _('1 Hour Before')
    FIFTEEN_MINUTES_BEFORE = '15minutes', _('15 Minutes Before')


class ReminderNotification(models.Model):
    """
    Model to track scheduled notifications for reminders
    """
    reminder = models.ForeignKey(
        Reminder,
        on_delete=models.CASCADE,
        related_name='notifications',
        help_text='The reminder this notification is for'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reminder_notifications',
        help_text='The user to notify'
    )
    notification_type = models.CharField(
        max_length=20,
        choices=NotificationType.choices,
        help_text='When to send the notification relative to the reminder'
    )
    scheduled_time = models.DateTimeField(
        help_text='When this notification should be sent'
    )
    status = models.CharField(
        max_length=20,
        choices=NotificationStatus.choices,
        default=NotificationStatus.PENDING,
        help_text='Current status of the notification'
    )
    sent_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text='When the notification was actually sent'
    )
    error_message = models.TextField(
        blank=True,
        help_text='Error message if notification failed'
    )
    created_at = TimeZoneAwareDateTimeField(
        default=timezone.now
    )
    updated_at = TimeZoneAwareDateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ['scheduled_time']
        unique_together = [
            ['reminder', 'notification_type'],
        ]
        indexes = [
            models.Index(fields=['scheduled_time', 'status']),
            models.Index(fields=['user', 'status']),
        ]

    def __str__(self):
        return f"Notification for {self.reminder.title} - {self.get_notification_type_display()}"

    def is_due(self):
        """Check if this notification is due to be sent"""
        return (
            self.status == NotificationStatus.PENDING and 
            self.scheduled_time <= timezone.now()
        )

    def mark_as_sent(self):
        """Mark this notification as successfully sent"""
        self.status = NotificationStatus.SENT
        self.sent_at = timezone.now()
        self.save(update_fields=['status', 'sent_at', 'updated_at'])

    def mark_as_failed(self, error_message):
        """Mark this notification as failed with error message"""
        self.status = NotificationStatus.FAILED
        self.error_message = error_message
        self.save(update_fields=['status', 'error_message', 'updated_at'])

    def cancel(self):
        """Cancel this notification"""
        if self.status == NotificationStatus.PENDING:
            self.status = NotificationStatus.CANCELLED
            self.save(update_fields=['status', 'updated_at'])
