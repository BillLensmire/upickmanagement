# Generated manually to fix naive datetime warnings

from django.db import migrations, models
from django.utils import timezone
import datetime


def fix_naive_datetimes(apps, schema_editor):
    """
    Fix any naive datetimes in the Reminder model by converting them to timezone-aware datetimes.
    """
    Reminder = apps.get_model('reminders', 'Reminder')
    
    for reminder in Reminder.objects.all():
        # Check if created_at is naive and fix it
        if reminder.created_at and timezone.is_naive(reminder.created_at):
            # Convert naive datetime to timezone-aware datetime
            aware_datetime = timezone.make_aware(reminder.created_at)
            reminder.created_at = aware_datetime
            reminder.save(update_fields=['created_at'])
        
        # Check if updated_at is naive and fix it
        if reminder.updated_at and timezone.is_naive(reminder.updated_at):
            # Convert naive datetime to timezone-aware datetime
            aware_datetime = timezone.make_aware(reminder.updated_at)
            reminder.updated_at = aware_datetime
            reminder.save(update_fields=['updated_at'])


class Migration(migrations.Migration):

    dependencies = [
        ('reminders', '0008_alter_reminder_repeat'),
    ]

    operations = [
        migrations.RunPython(fix_naive_datetimes, migrations.RunPython.noop),
    ]
