from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth import get_user_model
from datetime import timedelta
from apps.reminders.models import Reminder, ReminderNotification, NotificationStatus, NotificationType
from apps.reminders.notification_service import NotificationService
import logging

logger = logging.getLogger(__name__)
User = get_user_model()


class Command(BaseCommand):
    help = 'Test notification system functionality'

    def add_arguments(self, parser):
        parser.add_argument(
            '--user-email',
            type=str,
            help='Email of user to create test reminders for',
        )
        parser.add_argument(
            '--cleanup',
            action='store_true',
            help='Clean up test data after running tests',
        )
        parser.add_argument(
            '--send-test',
            action='store_true',
            help='Actually send a test notification email',
        )

    def handle(self, *args, **options):
        user_email = options.get('user_email')
        cleanup = options.get('cleanup')
        send_test = options.get('send_test')

        self.stdout.write(self.style.SUCCESS('=' * 70))
        self.stdout.write(self.style.SUCCESS('NOTIFICATION SYSTEM TEST'))
        self.stdout.write(self.style.SUCCESS('=' * 70))

        # Get test user
        if user_email:
            try:
                user = User.objects.get(email=user_email)
            except User.DoesNotExist:
                self.stdout.write(self.style.ERROR(f'User with email {user_email} not found'))
                return
        else:
            user = User.objects.filter(is_active=True).first()
            if not user:
                self.stdout.write(self.style.ERROR('No active users found'))
                return

        self.stdout.write(f'\nUsing test user: {user.username} ({user.email})')
        
        # Get user's first group
        group = user.groups.first()
        if not group:
            self.stdout.write(self.style.WARNING('User has no groups - tests may be limited'))

        # Run test suite
        test_results = {
            'passed': 0,
            'failed': 0,
            'warnings': 0
        }

        self.stdout.write('\n' + '=' * 70)
        self.stdout.write('TEST 1: Create reminder with future notifications')
        self.stdout.write('=' * 70)
        test_results = self._test_future_notifications(user, group, test_results)

        self.stdout.write('\n' + '=' * 70)
        self.stdout.write('TEST 2: Create reminder with past due date (should skip notifications)')
        self.stdout.write('=' * 70)
        test_results = self._test_past_notifications(user, group, test_results)

        self.stdout.write('\n' + '=' * 70)
        self.stdout.write('TEST 3: Update reminder and verify notification recreation')
        self.stdout.write('=' * 70)
        test_results = self._test_notification_update(user, group, test_results)

        self.stdout.write('\n' + '=' * 70)
        self.stdout.write('TEST 4: Verify notification time calculations')
        self.stdout.write('=' * 70)
        test_results = self._test_time_calculations(user, group, test_results)

        self.stdout.write('\n' + '=' * 70)
        self.stdout.write('TEST 5: Test notification status transitions')
        self.stdout.write('=' * 70)
        test_results = self._test_status_transitions(user, group, test_results)

        self.stdout.write('\n' + '=' * 70)
        self.stdout.write('TEST 6: Verify duplicate prevention')
        self.stdout.write('=' * 70)
        test_results = self._test_duplicate_prevention(user, group, test_results)

        if send_test:
            self.stdout.write('\n' + '=' * 70)
            self.stdout.write('TEST 7: Send actual test email')
            self.stdout.write('=' * 70)
            test_results = self._test_email_sending(user, group, test_results)

        # Summary
        self.stdout.write('\n' + '=' * 70)
        self.stdout.write(self.style.SUCCESS('TEST SUMMARY'))
        self.stdout.write('=' * 70)
        self.stdout.write(f'Passed: {test_results["passed"]}')
        self.stdout.write(f'Failed: {test_results["failed"]}')
        self.stdout.write(f'Warnings: {test_results["warnings"]}')

        if test_results['failed'] == 0:
            self.stdout.write(self.style.SUCCESS('\n✓ All tests passed!'))
        else:
            self.stdout.write(self.style.ERROR(f'\n✗ {test_results["failed"]} test(s) failed'))

        # Cleanup
        if cleanup:
            self.stdout.write('\n' + '=' * 70)
            self.stdout.write('Cleaning up test data...')
            self._cleanup_test_data()
            self.stdout.write(self.style.SUCCESS('Cleanup complete'))

    def _test_future_notifications(self, user, group, results):
        """Test creating notifications for a future reminder"""
        try:
            # Create reminder 3 hours in the future
            future_time = timezone.now() + timedelta(hours=3)
            reminder = Reminder.objects.create(
                owner=user,
                group=group,
                title='TEST: Future Reminder',
                due_date=future_time.date(),
                due_time=future_time.time(),
                notify_2_hours_before=True,
                notify_1_hour_before=True,
                notify_15_minutes_before=True,
            )

            notifications = NotificationService.create_notifications_for_reminder(reminder)
            
            if len(notifications) == 3:
                self.stdout.write(self.style.SUCCESS(f'✓ Created {len(notifications)} notifications'))
                results['passed'] += 1
            else:
                self.stdout.write(self.style.ERROR(f'✗ Expected 3 notifications, got {len(notifications)}'))
                results['failed'] += 1

            # Verify notification times
            for notif in notifications:
                self.stdout.write(f'  - {notif.get_notification_type_display()}: {notif.scheduled_time}')
                if notif.status != NotificationStatus.PENDING:
                    self.stdout.write(self.style.ERROR(f'✗ Notification status is {notif.status}, expected PENDING'))
                    results['failed'] += 1

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'✗ Test failed with exception: {e}'))
            results['failed'] += 1

        return results

    def _test_past_notifications(self, user, group, results):
        """Test that notifications are not created for past times"""
        try:
            # Create reminder 24 hours in the past (well past all notification windows)
            past_time = timezone.now() - timedelta(hours=24)
            reminder = Reminder.objects.create(
                owner=user,
                group=group,
                title='TEST: Past Reminder',
                due_date=past_time.date(),
                due_time=past_time.time(),
                notify_2_hours_before=True,
                notify_1_hour_before=True,
                notify_15_minutes_before=True,
            )

            notifications = NotificationService.create_notifications_for_reminder(reminder)
            
            if len(notifications) == 0:
                self.stdout.write(self.style.SUCCESS('✓ Correctly skipped past notifications'))
                results['passed'] += 1
            else:
                self.stdout.write(self.style.ERROR(f'✗ Should not create notifications for past times, got {len(notifications)}'))
                # Show details about what was created
                for notif in notifications:
                    self.stdout.write(f'  Created: {notif.get_notification_type_display()} at {notif.scheduled_time}')
                results['failed'] += 1

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'✗ Test failed with exception: {e}'))
            results['failed'] += 1

        return results

    def _test_notification_update(self, user, group, results):
        """Test updating a reminder and recreating notifications"""
        try:
            # Create initial reminder
            future_time = timezone.now() + timedelta(hours=5)
            reminder = Reminder.objects.create(
                owner=user,
                group=group,
                title='TEST: Update Test',
                due_date=future_time.date(),
                due_time=future_time.time(),
                notify_2_hours_before=True,
            )

            initial_notifications = NotificationService.create_notifications_for_reminder(reminder)
            initial_count = len(initial_notifications)

            # Update reminder to add more notifications
            reminder.notify_1_hour_before = True
            reminder.notify_15_minutes_before = True
            reminder.save()

            updated_notifications = NotificationService.create_notifications_for_reminder(reminder)
            updated_count = len(updated_notifications)

            if updated_count == 3 and initial_count == 1:
                self.stdout.write(self.style.SUCCESS(f'✓ Updated notifications: {initial_count} -> {updated_count}'))
                results['passed'] += 1
            else:
                self.stdout.write(self.style.ERROR(f'✗ Expected 1 -> 3 notifications, got {initial_count} -> {updated_count}'))
                results['failed'] += 1

            # Verify old notifications were deleted
            old_notifs = ReminderNotification.objects.filter(reminder=reminder, status=NotificationStatus.PENDING)
            if old_notifs.count() == 3:
                self.stdout.write(self.style.SUCCESS('✓ Old notifications properly replaced'))
                results['passed'] += 1
            else:
                self.stdout.write(self.style.WARNING(f'⚠ Found {old_notifs.count()} pending notifications, expected 3'))
                results['warnings'] += 1

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'✗ Test failed with exception: {e}'))
            results['failed'] += 1

        return results

    def _test_time_calculations(self, user, group, results):
        """Test that notification times are calculated correctly"""
        try:
            # Create reminder at a specific time (timezone-aware)
            # Use a time well in the future to avoid any edge cases
            target_time = timezone.now().replace(hour=14, minute=0, second=0, microsecond=0) + timedelta(days=1)
            
            # Create the reminder (this will store date and time separately)
            reminder = Reminder.objects.create(
                owner=user,
                group=group,
                title='TEST: Time Calculation',
                due_date=target_time.date(),
                due_time=target_time.time(),
                notify_2_hours_before=True,
                notify_1_hour_before=True,
                notify_15_minutes_before=True,
            )

            # Get notifications created by the service
            notifications = NotificationService.create_notifications_for_reminder(reminder)
            
            # Recreate the due_datetime the same way the service does
            from datetime import datetime
            due_datetime = datetime.combine(reminder.due_date, reminder.due_time)
            if timezone.is_naive(due_datetime):
                due_datetime = timezone.make_aware(due_datetime)
            
            # Expected times (calculated the same way as the service)
            expected_times = {
                NotificationType.TWO_HOURS_BEFORE: due_datetime - timedelta(hours=2),
                NotificationType.ONE_HOUR_BEFORE: due_datetime - timedelta(hours=1),
                NotificationType.FIFTEEN_MINUTES_BEFORE: due_datetime - timedelta(minutes=15),
            }

            all_correct = True
            for notif in notifications:
                expected = expected_times[notif.notification_type]
                # Compare the actual times - they should be exactly equal
                time_diff = abs((notif.scheduled_time - expected).total_seconds())
                if time_diff < 1:  # Allow 1 second tolerance for processing time
                    self.stdout.write(self.style.SUCCESS(f'✓ {notif.get_notification_type_display()}: {notif.scheduled_time}'))
                else:
                    self.stdout.write(self.style.ERROR(
                        f'✗ {notif.get_notification_type_display()}: '
                        f'Expected {expected}, got {notif.scheduled_time} (diff: {time_diff}s)'
                    ))
                    all_correct = False

            if all_correct:
                results['passed'] += 1
            else:
                results['failed'] += 1

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'✗ Test failed with exception: {e}'))
            results['failed'] += 1

        return results

    def _test_status_transitions(self, user, group, results):
        """Test notification status transitions"""
        try:
            future_time = timezone.now() + timedelta(hours=2)
            reminder = Reminder.objects.create(
                owner=user,
                group=group,
                title='TEST: Status Transitions',
                due_date=future_time.date(),
                due_time=future_time.time(),
                notify_1_hour_before=True,
            )

            notifications = NotificationService.create_notifications_for_reminder(reminder)
            notif = notifications[0]

            # Test mark_as_sent
            notif.mark_as_sent()
            notif.refresh_from_db()
            if notif.status == NotificationStatus.SENT and notif.sent_at:
                self.stdout.write(self.style.SUCCESS('✓ mark_as_sent() works correctly'))
                results['passed'] += 1
            else:
                self.stdout.write(self.style.ERROR('✗ mark_as_sent() failed'))
                results['failed'] += 1

            # Create another for testing mark_as_failed
            future_time2 = timezone.now() + timedelta(hours=3)
            reminder2 = Reminder.objects.create(
                owner=user,
                group=group,
                title='TEST: Status Transitions 2',
                due_date=future_time2.date(),
                due_time=future_time2.time(),
                notify_1_hour_before=True,
            )
            notifications2 = NotificationService.create_notifications_for_reminder(reminder2)
            notif2 = notifications2[0]

            # Test mark_as_failed
            error_msg = "Test error message"
            notif2.mark_as_failed(error_msg)
            notif2.refresh_from_db()
            if notif2.status == NotificationStatus.FAILED and notif2.error_message == error_msg:
                self.stdout.write(self.style.SUCCESS('✓ mark_as_failed() works correctly'))
                results['passed'] += 1
            else:
                self.stdout.write(self.style.ERROR('✗ mark_as_failed() failed'))
                results['failed'] += 1

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'✗ Test failed with exception: {e}'))
            results['failed'] += 1

        return results

    def _test_duplicate_prevention(self, user, group, results):
        """Test that duplicate notifications are prevented"""
        try:
            future_time = timezone.now() + timedelta(hours=4)
            reminder = Reminder.objects.create(
                owner=user,
                group=group,
                title='TEST: Duplicate Prevention',
                due_date=future_time.date(),
                due_time=future_time.time(),
                notify_1_hour_before=True,
            )

            # Create notifications twice
            notifications1 = NotificationService.create_notifications_for_reminder(reminder)
            notifications2 = NotificationService.create_notifications_for_reminder(reminder)

            # Should have same count (old ones deleted)
            total_notifs = ReminderNotification.objects.filter(reminder=reminder).count()
            
            if total_notifs == 1:
                self.stdout.write(self.style.SUCCESS('✓ Duplicate prevention works correctly'))
                results['passed'] += 1
            else:
                self.stdout.write(self.style.ERROR(f'✗ Found {total_notifs} notifications, expected 1'))
                results['failed'] += 1

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'✗ Test failed with exception: {e}'))
            results['failed'] += 1

        return results

    def _test_email_sending(self, user, group, results):
        """Test actual email sending (requires proper email configuration)"""
        try:
            # Create a notification due now
            now = timezone.now()
            reminder = Reminder.objects.create(
                owner=user,
                group=group,
                title='TEST: Email Sending',
                notes='This is a test notification email',
                due_date=now.date(),
                due_time=(now + timedelta(minutes=5)).time(),
                notify_15_minutes_before=False,
                notify_1_hour_before=False,
                notify_2_hours_before=False,
            )

            # Manually create a notification that's due now
            notif = ReminderNotification.objects.create(
                reminder=reminder,
                user=user,
                notification_type=NotificationType.FIFTEEN_MINUTES_BEFORE,
                scheduled_time=now - timedelta(seconds=1),
                status=NotificationStatus.PENDING
            )

            self.stdout.write(f'Attempting to send test email to {user.email}...')
            
            try:
                NotificationService.send_notification(notif)
                notif.refresh_from_db()
                
                if notif.status == NotificationStatus.SENT:
                    self.stdout.write(self.style.SUCCESS(f'✓ Test email sent successfully to {user.email}'))
                    results['passed'] += 1
                else:
                    self.stdout.write(self.style.ERROR(f'✗ Email status is {notif.status}, expected SENT'))
                    results['failed'] += 1
                    
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'✗ Failed to send email: {e}'))
                self.stdout.write(self.style.WARNING('Check your email configuration in settings.py'))
                results['failed'] += 1

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'✗ Test failed with exception: {e}'))
            results['failed'] += 1

        return results

    def _cleanup_test_data(self):
        """Clean up test reminders and notifications"""
        test_reminders = Reminder.objects.filter(title__startswith='TEST:')
        count = test_reminders.count()
        test_reminders.delete()
        self.stdout.write(f'Deleted {count} test reminder(s) and their notifications')
