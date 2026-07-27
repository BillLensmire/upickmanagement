from datetime import timedelta
from django.utils import timezone
from django.db import transaction
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.urls import reverse
import logging

from .models import Reminder, ReminderNotification, NotificationType, NotificationStatus

logger = logging.getLogger(__name__)


class NotificationService:
    """
    Service class to manage reminder notifications
    """
    
    # Mapping of notification types to time deltas
    NOTIFICATION_DELTAS = {
        NotificationType.TWO_HOURS_BEFORE: timedelta(hours=2),
        NotificationType.ONE_HOUR_BEFORE: timedelta(hours=1),
        NotificationType.FIFTEEN_MINUTES_BEFORE: timedelta(minutes=15),
    }
    
    @classmethod
    def create_notifications_for_reminder(cls, reminder):
        """
        Create notification records for a reminder based on its notification preferences
        """
        if not reminder.due_date or not reminder.due_time:
            return []
        
        # Combine due_date and due_time into a single datetime
        # Use timezone.datetime to get the datetime class that works with Django's timezone
        from datetime import datetime
        due_datetime = datetime.combine(reminder.due_date, reminder.due_time)
        # Make timezone-aware in the current timezone
        if timezone.is_naive(due_datetime):
            due_datetime = timezone.make_aware(due_datetime)
        
        notifications_created = []
        
        with transaction.atomic():
            # Delete any existing notifications for this reminder to avoid duplicates
            cls.cancel_notifications_for_reminder(reminder)
            
            # Create notifications based on reminder preferences
            if reminder.notify_2_hours_before:
                notification = cls._create_single_notification(
                    reminder, NotificationType.TWO_HOURS_BEFORE, due_datetime
                )
                if notification:
                    notifications_created.append(notification)
            
            if reminder.notify_1_hour_before:
                notification = cls._create_single_notification(
                    reminder, NotificationType.ONE_HOUR_BEFORE, due_datetime
                )
                if notification:
                    notifications_created.append(notification)
            
            if reminder.notify_15_minutes_before:
                notification = cls._create_single_notification(
                    reminder, NotificationType.FIFTEEN_MINUTES_BEFORE, due_datetime
                )
                if notification:
                    notifications_created.append(notification)
        
        return notifications_created
    
    @classmethod
    def _create_single_notification(cls, reminder, notification_type, due_datetime):
        """
        Create a single notification record
        """
        delta = cls.NOTIFICATION_DELTAS.get(notification_type)
        if not delta:
            return None
        
        scheduled_time = due_datetime - delta
        
        # Don't create notifications for times that have already passed
        if scheduled_time <= timezone.now():
            logger.info(
                f"Skipping notification creation for reminder {reminder.id} "
                f"({notification_type}) - scheduled time is in the past"
            )
            return None
        
        try:
            notification = ReminderNotification.objects.create(
                reminder=reminder,
                user=reminder.owner,
                notification_type=notification_type,
                scheduled_time=scheduled_time
            )
            logger.info(
                f"Created notification {notification.id} for reminder {reminder.id} "
                f"scheduled for {scheduled_time}"
            )
            return notification
        except Exception as e:
            logger.error(
                f"Failed to create notification for reminder {reminder.id}: {e}"
            )
            return None
    
    @classmethod
    def cancel_notifications_for_reminder(cls, reminder):
        """
        Cancel all pending notifications for a reminder
        """
        # Only delete pending notifications, keep sent/failed for history
        notifications_qs = ReminderNotification.objects.filter(
            reminder=reminder,
            status=NotificationStatus.PENDING
        )
        deleted_count, _ = notifications_qs.delete()
        logger.info(f"Removed {deleted_count} pending notifications for reminder {reminder.id}")
        return deleted_count
    
    @classmethod
    def process_due_notifications(cls):
        """
        Process all notifications that are due to be sent
        """
        due_notifications = ReminderNotification.objects.filter(
            status=NotificationStatus.PENDING,
            scheduled_time__lte=timezone.now()
        ).select_related('reminder', 'user')
        
        processed_count = 0
        for notification in due_notifications:
            try:
                cls.send_notification(notification)
                processed_count += 1
            except Exception as e:
                logger.error(
                    f"Failed to process notification {notification.id}: {e}"
                )
                notification.mark_as_failed(str(e))
        
        logger.info(f"Processed {processed_count} due notifications")
        return processed_count
    
    @classmethod
    def send_notification(cls, notification):
        """
        Send a single notification (currently via email, can be extended for other methods)
        """
        try:
            # Prepare email content
            subject = f"Reminder: {notification.reminder.title}"
            
            # Get base URL from settings or construct it
            base_url = getattr(settings, 'SITE_URL', 'http://localhost:8010')
            
            context = {
                'reminder': notification.reminder,
                'notification': notification,
                'user': notification.user,
                'reminder_url': cls._get_reminder_url(notification.reminder),
                'base_url': base_url,
            }
            
            # Render email templates
            html_message = render_to_string('reminders/emails/notification.html', context)
            text_message = render_to_string('reminders/emails/notification.txt', context)
            
            # Send email
            send_mail(
                subject=subject,
                message=text_message,
                html_message=html_message,
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@example.com'),
                recipient_list=[notification.user.email],
                fail_silently=False
            )
            
            notification.mark_as_sent()
            logger.info(f"Sent notification {notification.id} to {notification.user.email}")

            # Web Push notification
            try:
                from apps.pwa.push_service import PushService
                time_str = notification.reminder.due_time.strftime('%I:%M %p') if notification.reminder.due_time else ''
                push_body = f"Due {notification.reminder.due_date} {time_str}".strip()
                reminder_url = cls._get_reminder_url(notification.reminder)
                PushService.send(
                    user=notification.user,
                    title=f"Reminder: {notification.reminder.title}",
                    body=push_body,
                    url=reminder_url,
                    tag=f"reminder-{notification.reminder.id}",
                )
            except Exception as push_err:
                logger.warning(f"Push notification failed for notification {notification.id}: {push_err}")

        except Exception as e:
            error_msg = f"Failed to send notification {notification.id}: {e}"
            logger.error(error_msg)
            notification.mark_as_failed(error_msg)
            raise
    
    @classmethod
    def _get_reminder_url(cls, reminder):
        """
        Get the full URL for a reminder (for use in emails)
        """
        try:
            return reverse('reminders:reminder_detail', kwargs={'pk': reminder.pk})
        except:
            return reverse('reminders:reminder_list')
    
    @classmethod
    def cleanup_old_notifications(cls, days_old=30):
        """
        Clean up old notifications that are no longer needed
        """
        cutoff_date = timezone.now() - timedelta(days=days_old)
        
        old_notifications = ReminderNotification.objects.filter(
            created_at__lt=cutoff_date
        ).exclude(
            status=NotificationStatus.PENDING
        )
        
        count = old_notifications.count()
        old_notifications.delete()
        
        logger.info(f"Cleaned up {count} old notifications")
        return count
