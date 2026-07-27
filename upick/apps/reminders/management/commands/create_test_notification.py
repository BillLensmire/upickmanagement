from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from apps.reminders.models import (
    Reminder,
    ReminderNotification,
    NotificationType,
)


class Command(BaseCommand):
    help = (
        "Create a due reminder notification that can be processed by the "
        "`process_notifications` management command to verify email sending."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--user-email",
            dest="user_email",
            required=True,
            help="Email address of the user who should receive the test notification.",
        )
        parser.add_argument(
            "--notification-type",
            dest="notification_type",
            choices=[
                NotificationType.TWO_HOURS_BEFORE,
                NotificationType.ONE_HOUR_BEFORE,
                NotificationType.FIFTEEN_MINUTES_BEFORE,
            ],
            default=NotificationType.FIFTEEN_MINUTES_BEFORE,
            help="Which reminder notification offset to emulate.",
        )
        parser.add_argument(
            "--scheduled-minutes-ago",
            dest="minutes_ago",
            type=int,
            default=1,
            help=(
                "How many minutes in the past the test notification should be "
                "scheduled so that it is due immediately."
            ),
        )

    def handle(self, *args, **options):
        user_email = options["user_email"]
        notification_type = options["notification_type"]
        minutes_ago = options["minutes_ago"]

        UserModel = get_user_model()
        try:
            user = UserModel.objects.get(email=user_email)
        except UserModel.DoesNotExist:
            raise CommandError(f"No user found with email '{user_email}'.")

        group = user.groups.first()
        if not group:
            raise CommandError(
                "The specified user must belong to at least one group to own reminders."
            )

        now = timezone.localtime()
        due_datetime = now + timedelta(hours=1)

        notify_kwargs = {
            "notify_2_hours_before": notification_type == NotificationType.TWO_HOURS_BEFORE,
            "notify_1_hour_before": notification_type == NotificationType.ONE_HOUR_BEFORE,
            "notify_15_minutes_before": notification_type == NotificationType.FIFTEEN_MINUTES_BEFORE,
        }

        reminder = Reminder.objects.create(
            owner=user,
            group=group,
            title="Test Reminder Notification",
            notes="Auto-generated to verify email delivery.",
            due_date=due_datetime.date(),
            due_time=due_datetime.time(),
            **notify_kwargs,
        )

        scheduled_time = timezone.now() - timedelta(minutes=abs(minutes_ago))

        notification = ReminderNotification.objects.create(
            reminder=reminder,
            user=user,
            notification_type=notification_type,
            scheduled_time=scheduled_time,
        )

        self.stdout.write(self.style.SUCCESS("Created test reminder notification."))
        self.stdout.write(f"  • Reminder ID: {reminder.pk}")
        self.stdout.write(f"  • Notification ID: {notification.pk}")
        self.stdout.write(f"  • Scheduled time: {scheduled_time}")
        self.stdout.write("")
        self.stdout.write("Next steps to verify email sending:")
        self.stdout.write(
            "  1. Run `python manage.py process_notifications` (optionally --settings as needed)."
        )
        self.stdout.write(
            "  2. Confirm that the command reports at least one processed notification."
        )
        self.stdout.write(
            "  3. Check the inbox for {user_email} to ensure the reminder email was delivered."
        )
        self.stdout.write(
            "  4. Delete or mark the test reminder as completed once verification is finished."
        )
