from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.reminders.notification_service import NotificationService
from apps.reminders.models import ReminderNotification, NotificationStatus
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Process due reminder notifications and send them to users'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show notifications that would be processed without actually sending them',
        )
        parser.add_argument(
            '--cleanup',
            action='store_true',
            help='Clean up old notifications after processing',
        )
        parser.add_argument(
            '--cleanup-days',
            type=int,
            default=30,
            help='Number of days to keep old notifications (default: 30)',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        cleanup = options['cleanup']
        cleanup_days = options['cleanup_days']

        self.stdout.write(
            self.style.SUCCESS(
                f"Processing reminder notifications... (dry run: {dry_run})"
            )
        )

        # Get due notifications
        due_notifications = ReminderNotification.objects.filter(
            status=NotificationStatus.PENDING,
            scheduled_time__lte=timezone.now()
        ).select_related('reminder', 'user')

        notification_count = due_notifications.count()
        
        if notification_count == 0:
            self.stdout.write(
                self.style.WARNING("No due notifications found.")
            )
            if cleanup:
                self._cleanup_old_notifications(cleanup_days)
            return

        self.stdout.write(
            f"Found {notification_count} due notification(s) to process:"
        )

        for notification in due_notifications:
            self.stdout.write(
                f"  - {notification.reminder.title} "
                f"({notification.get_notification_type_display()}) "
                f"for {notification.user.email} "
                f"scheduled at {notification.scheduled_time}"
            )

        if dry_run:
            self.stdout.write(
                self.style.WARNING(
                    "Dry run mode - no notifications were actually sent."
                )
            )
            return

        # Process the notifications
        try:
            processed_count = NotificationService.process_due_notifications()
            
            if processed_count > 0:
                self.stdout.write(
                    self.style.SUCCESS(
                        f"Successfully processed {processed_count} notification(s)."
                    )
                )
            else:
                self.stdout.write(
                    self.style.WARNING("No notifications were processed.")
                )

        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f"Error processing notifications: {e}")
            )
            logger.error(f"Error in process_notifications command: {e}")

        # Optional cleanup
        if cleanup:
            self._cleanup_old_notifications(cleanup_days)

    def _cleanup_old_notifications(self, cleanup_days):
        """Clean up old notifications"""
        self.stdout.write("Cleaning up old notifications...")
        
        try:
            cleaned_count = NotificationService.cleanup_old_notifications(cleanup_days)
            
            if cleaned_count > 0:
                self.stdout.write(
                    self.style.SUCCESS(
                        f"Cleaned up {cleaned_count} old notification(s)."
                    )
                )
            else:
                self.stdout.write("No old notifications to clean up.")
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f"Error during cleanup: {e}")
            )
            logger.error(f"Error during notification cleanup: {e}")
