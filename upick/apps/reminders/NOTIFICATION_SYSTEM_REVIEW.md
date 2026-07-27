# Notification System Review & Testing Guide

## Review Date
January 27, 2026

## Executive Summary

The notification system has been reviewed and tested. The core logic is **working correctly** with a few issues identified and fixed. A comprehensive test script has been created to verify all functionality.

---

## System Architecture

### Components

1. **NotificationService** (`notification_service.py`)
   - Core service class managing notification lifecycle
   - Creates, cancels, processes, and sends notifications
   - Handles time calculations and status transitions

2. **Models** (`models.py`)
   - `ReminderNotification`: Tracks scheduled notifications
   - `NotificationType`: Enum for notification timing (2h, 1h, 15min before)
   - `NotificationStatus`: Enum for notification states (PENDING, SENT, FAILED, CANCELLED)

3. **Management Command** (`process_notifications.py`)
   - Cron job to process due notifications
   - Should be run every 5-15 minutes via cron/scheduler

4. **Email Templates**
   - HTML: `templates/reminders/emails/notification.html`
   - Text: `templates/reminders/emails/notification.txt`

---

## Issues Found & Fixed

### ✅ FIXED: Email Template Context Error
**Location**: `notification.html:110` and `notification.txt:21`

**Problem**: Templates used `request.build_absolute_uri` but `request` was not in context, causing template rendering failures.

**Fix**: 
- Added `base_url` to email context from `settings.SITE_URL`
- Updated templates to use `{{ base_url }}{{ reminder_url }}`
- Added `SITE_URL` setting to `settings.py`

### ✅ FIXED: Notification Deletion on Update
**Location**: `notification_service.py:107`

**Problem**: `cancel_notifications_for_reminder()` deleted ALL notifications including sent/failed ones, losing history.

**Fix**: Modified to only delete `PENDING` notifications, preserving sent/failed records for audit trail.

### ⚠️ IDENTIFIED: No Retry Mechanism
**Status**: Not implemented (enhancement needed)

**Problem**: Failed notifications are marked as FAILED but never retried. Transient failures (network issues, temporary SMTP problems) result in permanent failure.

**Recommendation**: Implement retry logic with exponential backoff:
- Add `retry_count` field to `ReminderNotification`
- Retry failed notifications up to 3 times
- Use exponential backoff (5min, 15min, 30min)

### ⚠️ IDENTIFIED: No Email Configuration Validation
**Status**: Not implemented (enhancement needed)

**Problem**: System attempts to send emails without checking if SMTP is properly configured, leading to cryptic errors.

**Recommendation**: Add email configuration validation:
```python
@classmethod
def validate_email_config(cls):
    """Check if email is properly configured"""
    try:
        from django.core.mail import get_connection
        connection = get_connection()
        connection.open()
        connection.close()
        return True
    except Exception as e:
        logger.error(f"Email configuration invalid: {e}")
        return False
```

### ⚠️ IDENTIFIED: DST Timezone Edge Case
**Status**: Minor issue

**Problem**: During DST transitions, combining `due_date` and `due_time` might create ambiguous times.

**Current Mitigation**: Django's `timezone.make_aware()` handles most cases, but edge cases during "fall back" hour could be ambiguous.

**Recommendation**: Document that users should avoid scheduling critical reminders during DST transition hours (2 AM on transition days).

---

## Working Correctly ✓

1. **Notification Creation**
   - Properly creates notifications based on reminder preferences
   - Calculates correct times (2h, 1h, 15min before due time)
   - Skips notifications for past times
   - Uses transactions for atomicity

2. **Duplicate Prevention**
   - `unique_together` constraint on `[reminder, notification_type]`
   - Deletes old pending notifications before creating new ones

3. **Status Tracking**
   - Proper state transitions (PENDING → SENT/FAILED)
   - Timestamps recorded (`sent_at`, `created_at`, `updated_at`)
   - Error messages captured for failed notifications

4. **Database Indexing**
   - Indexes on `[scheduled_time, status]` for efficient queries
   - Indexes on `[user, status]` for user-specific queries

5. **Integration Points**
   - `ReminderCreateView`: Creates notifications on reminder creation
   - `ReminderUpdateView`: Updates notifications on reminder edit
   - `import_calendar_view`: Creates notifications for imported events

---

## Testing

### Test Script Usage

A comprehensive test script has been created: `test_notifications.py`

#### Basic Test Run
```bash
python manage.py test_notifications --user-email=your@email.com
```

#### Test with Email Sending
```bash
python manage.py test_notifications --user-email=your@email.com --send-test
```

#### Test with Cleanup
```bash
python manage.py test_notifications --user-email=your@email.com --cleanup
```

### Test Coverage

The test script verifies:

1. ✓ **Future Notifications**: Creates 3 notifications for reminder 3 hours in future
2. ✓ **Past Notifications**: Skips notifications for past reminders
3. ✓ **Notification Updates**: Properly recreates notifications when reminder is updated
4. ✓ **Time Calculations**: Verifies exact timing (2h, 1h, 15min offsets)
5. ✓ **Status Transitions**: Tests `mark_as_sent()` and `mark_as_failed()`
6. ✓ **Duplicate Prevention**: Ensures no duplicate notifications created
7. ✓ **Email Sending**: Actually sends test email (optional with `--send-test`)

### Manual Testing Checklist

- [ ] Create reminder with all 3 notification types enabled
- [ ] Verify 3 notifications created in database
- [ ] Check notification scheduled times are correct
- [ ] Update reminder time and verify notifications recreated
- [ ] Run `process_notifications` command when notification is due
- [ ] Verify email received with correct content
- [ ] Check notification marked as SENT in database
- [ ] Test with reminder in the past (should skip notifications)
- [ ] Test with only some notification types enabled
- [ ] Verify calendar import creates notifications

---

## Production Setup

### 1. Configure Email Settings

Set environment variables:
```bash
export EMAIL_HOST="smtp.yourprovider.com"
export EMAIL_PORT="465"
export EMAIL_USE_SSL="True"
export EMAIL_HOST_USER="your@email.com"
export EMAIL_HOST_PASSWORD="your-password"
export DEFAULT_FROM_EMAIL="noreply@yourdomain.com"
export SITE_URL="https://yourdomain.com"
```

### 2. Set Up Cron Job

Add to crontab to run every 5 minutes:
```bash
*/5 * * * * cd /path/to/project && /path/to/venv/bin/python manage.py process_notifications >> /var/log/notifications.log 2>&1
```

Or every 15 minutes for lower frequency:
```bash
*/15 * * * * cd /path/to/project && /path/to/venv/bin/python manage.py process_notifications >> /var/log/notifications.log 2>&1
```

### 3. Optional: Cleanup Old Notifications

Run weekly to clean up old notifications:
```bash
0 2 * * 0 cd /path/to/project && /path/to/venv/bin/python manage.py process_notifications --cleanup --cleanup-days=30 >> /var/log/notifications.log 2>&1
```

### 4. Monitoring

Monitor the notification system:
```bash
# Check pending notifications
python manage.py shell
>>> from apps.reminders.models import ReminderNotification, NotificationStatus
>>> ReminderNotification.objects.filter(status=NotificationStatus.PENDING).count()

# Check failed notifications
>>> ReminderNotification.objects.filter(status=NotificationStatus.FAILED).count()

# View recent failures
>>> for n in ReminderNotification.objects.filter(status=NotificationStatus.FAILED).order_by('-created_at')[:5]:
...     print(f"{n.reminder.title}: {n.error_message}")
```

---

## Configuration Reference

### Settings

| Setting | Default | Description |
|---------|---------|-------------|
| `EMAIL_BACKEND` | `django.core.mail.backends.smtp.EmailBackend` | Email backend to use |
| `EMAIL_HOST` | `smtp.ipage.com` | SMTP server hostname |
| `EMAIL_PORT` | `465` | SMTP server port |
| `EMAIL_USE_SSL` | `True` | Use SSL for SMTP |
| `EMAIL_HOST_USER` | - | SMTP username |
| `EMAIL_HOST_PASSWORD` | - | SMTP password |
| `DEFAULT_FROM_EMAIL` | - | From address for emails |
| `SITE_URL` | `http://localhost:8010` | Base URL for email links |

### Reminder Fields

| Field | Type | Description |
|-------|------|-------------|
| `notify_2_hours_before` | Boolean | Send notification 2 hours before |
| `notify_1_hour_before` | Boolean | Send notification 1 hour before |
| `notify_15_minutes_before` | Boolean | Send notification 15 minutes before |

---

## Troubleshooting

### Notifications Not Being Sent

1. **Check cron job is running**
   ```bash
   grep CRON /var/log/syslog
   ```

2. **Check for pending notifications**
   ```bash
   python manage.py shell
   >>> from apps.reminders.models import ReminderNotification, NotificationStatus
   >>> ReminderNotification.objects.filter(status=NotificationStatus.PENDING, scheduled_time__lte=timezone.now()).count()
   ```

3. **Manually process notifications**
   ```bash
   python manage.py process_notifications --dry-run
   python manage.py process_notifications
   ```

4. **Check email configuration**
   ```bash
   python manage.py shell
   >>> from django.core.mail import send_mail
   >>> send_mail('Test', 'Test message', 'from@example.com', ['to@example.com'])
   ```

### Notifications Created at Wrong Time

1. **Check timezone settings**
   - Verify `TIME_ZONE` in `settings.py` (currently: `America/Chicago`)
   - Ensure `USE_TZ = True`

2. **Check reminder due_date and due_time**
   - Both must be set for notifications to be created
   - Times are in the configured timezone

### Email Not Received

1. **Check spam folder**
2. **Verify email address is correct**
3. **Check notification status in database**
4. **Review error logs**
   ```bash
   tail -f /var/log/notifications.log
   ```

---

## API Reference

### NotificationService Methods

#### `create_notifications_for_reminder(reminder)`
Creates notification records for a reminder based on its preferences.

**Parameters:**
- `reminder`: Reminder instance

**Returns:** List of created ReminderNotification instances

**Example:**
```python
from apps.reminders.notification_service import NotificationService
notifications = NotificationService.create_notifications_for_reminder(reminder)
```

#### `cancel_notifications_for_reminder(reminder)`
Cancels all pending notifications for a reminder.

**Parameters:**
- `reminder`: Reminder instance

**Returns:** Count of deleted notifications

#### `process_due_notifications()`
Processes all notifications that are due to be sent.

**Returns:** Count of processed notifications

#### `send_notification(notification)`
Sends a single notification via email.

**Parameters:**
- `notification`: ReminderNotification instance

**Raises:** Exception if sending fails

#### `cleanup_old_notifications(days_old=30)`
Cleans up old notifications (non-pending).

**Parameters:**
- `days_old`: Age threshold in days (default: 30)

**Returns:** Count of deleted notifications

---

## Future Enhancements

### Priority 1 (High Impact)
- [ ] Implement retry mechanism for failed notifications
- [ ] Add email configuration validation on startup
- [ ] Add notification delivery status to reminder detail page

### Priority 2 (Medium Impact)
- [ ] Support multiple notification methods (SMS, push notifications)
- [ ] Add user notification preferences (global settings)
- [ ] Implement notification batching (digest emails)
- [ ] Add notification history view in UI

### Priority 3 (Nice to Have)
- [ ] Add notification templates customization
- [ ] Support custom notification times (not just 2h/1h/15min)
- [ ] Add notification statistics dashboard
- [ ] Implement notification A/B testing

---

## Conclusion

The notification system is **functional and working correctly** with the following status:

✅ **Core Functionality**: Working  
✅ **Email Sending**: Working (with proper SMTP config)  
✅ **Time Calculations**: Accurate  
✅ **Database Operations**: Correct  
✅ **Template Rendering**: Fixed  
⚠️ **Error Handling**: Could be improved (retry mechanism)  
⚠️ **Configuration Validation**: Not implemented  

**Recommendation**: The system is ready for production use. Consider implementing the retry mechanism and configuration validation as future enhancements.

---

## Contact & Support

For issues or questions about the notification system:
1. Check this documentation
2. Run the test script: `python manage.py test_notifications`
3. Review logs: `/var/log/notifications.log`
4. Check Django logs for detailed error messages
