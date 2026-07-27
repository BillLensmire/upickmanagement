from django.db import models
from django.contrib.auth.models import Group
from django.utils import timezone
from apps.common.utils import get_photo_user_dir


def get_worklog_photo_upload_path(instance, filename):
    return get_photo_user_dir('worklog_photos', filename)


class CustomWorkClient(models.Model):
    """Model for tracking clients for custom work like fruit tree pruning"""
    WORK_TYPE_CHOICES = [
        ('FRUIT_TREE_PRUNING', 'Fruit Tree Pruning'),
        ('LANDSCAPE_MAINTENANCE', 'Landscape Maintenance'),
        ('GARDEN_DESIGN', 'Garden Design'),
        ('PLANTING', 'Planting'),
        ('MULCHING', 'Mulching'),
        ('WEEDING', 'Weeding'),
        ('CONSULTATION', 'Consultation'),
        ('OTHER', 'Other'),
    ]
    
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this client belongs to'
    )
    
    # Client Information
    name = models.CharField(
        max_length=200,
        help_text='Client name'
    )
    street_address = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text='Street address'
    )
    city = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text='City'
    )
    state_province = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text='State or Province'
    )
    postal_code = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        help_text='Postal code or ZIP code'
    )
    country = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        default='USA',
        help_text='Country'
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        help_text='Phone number'
    )
    email = models.EmailField(
        blank=True,
        null=True,
        help_text='Email address'
    )
    
    # Work Information
    work_type = models.CharField(
        max_length=30,
        choices=WORK_TYPE_CHOICES,
        default='FRUIT_TREE_PRUNING',
        help_text='Type of work to be performed'
    )
    work_description = models.TextField(
        blank=True,
        null=True,
        help_text='Detailed description of the work'
    )
    
    # Planning Dates
    planned_start_date = models.DateField(
        null=True,
        blank=True,
        help_text='Planned start date for the work'
    )
    planned_end_date = models.DateField(
        null=True,
        blank=True,
        help_text='Planned end date for the work'
    )
    
    # Additional Information
    notes = models.TextField(
        blank=True,
        null=True,
        help_text='Additional notes about the client or work'
    )
    
    # Status
    is_active = models.BooleanField(
        default=True,
        help_text='Whether this client is currently active'
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Custom Work Client'
        verbose_name_plural = 'Custom Work Clients'
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} - {self.get_work_type_display()}"


class CustomWorkLog(models.Model):
    """Model for logging work performed for custom work clients"""
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this log entry belongs to'
    )
    
    client = models.ForeignKey(
        CustomWorkClient,
        on_delete=models.CASCADE,
        related_name='work_logs',
        help_text='The client this work log is for'
    )
    
    # Work Details
    work_date = models.DateField(
        default=timezone.now,
        help_text='Date the work was performed'
    )
    hours_worked = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Number of hours worked'
    )
    work_performed = models.TextField(
        help_text='Description of work performed'
    )
    
    # Materials/Costs
    materials_used = models.TextField(
        blank=True,
        null=True,
        help_text='Materials used during this work session'
    )
    cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Cost/charge for this work session'
    )
    
    # Additional Information
    notes = models.TextField(
        blank=True,
        null=True,
        help_text='Additional notes about this work session'
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Custom Work Log'
        verbose_name_plural = 'Custom Work Logs'
        ordering = ['-work_date']
    
    def __str__(self):
        return f"{self.client.name} - {self.work_date.strftime('%Y-%m-%d')}"


class CustomWorkLogPhoto(models.Model):
    """Model for storing multiple photos for a custom work log entry"""
    work_log = models.ForeignKey(
        CustomWorkLog,
        on_delete=models.CASCADE,
        related_name='photos',
        help_text='The work log this photo belongs to'
    )
    photo = models.ImageField(
        upload_to=get_worklog_photo_upload_path,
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
        verbose_name = 'Custom Work Log Photo'
        verbose_name_plural = 'Custom Work Log Photos'
        ordering = ['-created_at']
    
    def __str__(self):
        return f'Photo for {self.work_log} - {self.created_at.strftime("%Y-%m-%d")}'
