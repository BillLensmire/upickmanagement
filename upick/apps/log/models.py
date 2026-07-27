from django.db import models
from django.utils import timezone
from django.contrib.auth.models import Group
from apps.schedule.models import GardenBed
from datetime import date
from apps.common.utils import get_photo_user_dir, get_file_user_dir
from apps.planning.models import Supplier

def get_photo_upload_path(instance, filename):
    return get_photo_user_dir('log_photos',filename)

def get_file_upload_path(instance, filename):
    return get_file_user_dir('log_files',filename)

class LogEntryParent(models.Model):
    ENTRY_TYPE_CHOICES = [
        ('PLANTS', 'Plants'),
        ('FRUIT_TREE', 'Fruit Tree'),
        ('VEGETABLE', 'Vegetable'),
        ('FRUIT_BUSHES', 'Fruit Bushes'),
        ('NOTES_NEXT_YEAR', 'Notes for Next Year'),
        ('FOLIAR', 'Foliar'),
        ('COVER_CROP', 'Cover Crop'),
        ('PRODUCE_PLANNER', 'Produce Planner'),
        ('SCHEDULE', 'Schedule'),
        ('GENERAL', 'General'),
        ('HARVEST', 'Harvest'),
        ('GARDEN_BED', 'Garden Bed'),
        ('SEED_SOURCE', 'Seed Source'),
        ('CUTTINGS', 'Cuttings'),
        ('WEATHER', 'Weather')
    ]
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this log entry belongs to'
    )
    # Basic fields
    entry_type = models.CharField(
        max_length=20,
        choices=ENTRY_TYPE_CHOICES,
        help_text='Type of log entry'
    )

    title = models.CharField(
        max_length=100,
        help_text='Title of the log entry'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.group.name} - {self.created_at.strftime('%Y-%m-%d')}"
    
    class Meta:
        verbose_name = 'Log Entry Parent'
        verbose_name_plural = 'Log Entry Parents'
        ordering = ['-created_at']


class LogEntry( models.Model):
    log_entry_parent = models.ForeignKey(
        LogEntryParent,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The log entry parent this log entry belongs to'
    )
    
    log_date = models.DateField(
        default=date.today,
        help_text='Date of the log entry'
    )

    notes = models.TextField(
        blank=True,
        null=True,
        help_text='Main text content of the log entry'
    )

    # LaTeX support
    notes_includes_latex = models.BooleanField(
        default=False,
        help_text='Indicates if the notes include LaTeX'
    )

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Log Entry'
        verbose_name_plural = 'Log Entries'
        ordering = ['-log_date']

    def __str__(self):
        if self.log_date:
            ldate = self.log_date.strftime("%Y-%m-%d %H:%M")
        else:
            ldate = "N/A"
        return f'{self.get_entry_type_display()} - {ldate}'


class LogEntryPhoto(models.Model):
    """Model for storing multiple photos for a log entry"""
    log_entry = models.ForeignKey(
        LogEntry,
        on_delete=models.CASCADE,
        related_name='photos',
        help_text='The log entry this photo belongs to'
    )
    photo = models.ImageField(
        upload_to=get_photo_upload_path,
        help_text='Photo attachment'
    )
    caption = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text='Optional caption for the photo'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Log Entry Photo'
        verbose_name_plural = 'Log Entry Photos'
        ordering = ['-created_at']
    
    def __str__(self):
        return f'Photo for {self.log_entry} - {self.created_at.strftime("%Y-%m-%d")}'


class LogEntryFile(models.Model):
    """Model for storing files for a log entry"""
    log_entry = models.ForeignKey(
        LogEntry,
        on_delete=models.CASCADE,
        related_name='files',
        help_text='The log entry this file belongs to'
    )
    file = models.FileField(
        upload_to=get_file_upload_path,
        help_text='File attachment'
    )
    caption = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text='Optional caption for the file'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Log Entry File'
        verbose_name_plural = 'Log Entry Files'
        ordering = ['-created_at']
    
    def __str__(self):
        return f'File for {self.log_entry} - {self.created_at.strftime("%Y-%m-%d")}'