from django.db import models

# Create your models here.
#model to record user login/logout and browser info along with significant user actions


#future auditing
class UserAuditLog(models.Model):
    class UserAuditAction(models.TextChoices):
        LOGGED_IN = 'LOGGED_IN', 'Login'
        LOGGED_OUT = 'LOGGED_OUT', 'Logout'
        FAILED_LOGIN = 'FAILED_LOGIN', 'Failed Login'
        PASSWORD_CHANGED = 'PASSWORD_CHANGED', 'Password Changed'
        PASSWORD_RESET = 'PASSWORD_RESET', 'Password Reset'
        SESSION_START = 'SESSION_START', 'Session Start'
        SESSION_END = 'SESSION_END', 'Session End'
        NOTEBOOK_TODO_LIST = 'NOTEBOOK_TODO_LIST', 'Feature To Do List'
        NOTEBOOK_TODO_TASKS = 'NOTEBOOK_TODO_TASKS', 'Feature To Do Tasks'
        NOTEBOOK_GARDEN_LOG = 'NOTEBOOK_GARDEN_LOG', 'Feature Garden Log'
        NOTEBOOK_GARDEN_LOG_DETAIL = 'NOTEBOOK_GARDEN_LOG_DETAIL', 'Feature Garden Log Detail'
        NOTEBOOK_GARDEN_LOG_PHOTO = 'NOTEBOOK_GARDEN_LOG_PHOTO', 'Feature Garden Log Photo'
        NOTEBOOK_GARDEN_LOG_FILE = 'NOTEBOOK_GARDEN_LOG_FILE', 'Feature Garden Log File'
        ANNUALS_PLANTS = 'ANNUALS_PLANTS', 'Feature Annual Plants'
        VIEWED_HOME_PAGE = 'VIEWED_HOME', 'View Home'
        VIEWED_LOGIN_PAGE = 'VIEWED_LOGIN_PAGE', 'View Login Page'

    USER_ACTION_CHOICES = UserAuditAction.choices
    # user can be null if they are not authenticated
    user = models.ForeignKey(
        'auth.User',
        null=True,
        blank=True,
        on_delete=models.CASCADE
    )
    action = models.CharField(
        max_length=100,
        choices=USER_ACTION_CHOICES,
        default='LOGGED_IN'
    )
    browser_details = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )
    ip_address = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )
    hostname = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )
    session_id = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )
    base_description = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )
    request_json = models.TextField(
        null=True,
        blank=True
    )
    timestamp = models.DateTimeField(
        auto_now_add=True,
        help_text='Timestamp of the action'
    )
    
    def __str__(self):
        return f"{self.user} - {self.action} - {self.timestamp}"
    
    class Meta:
        verbose_name = 'User Audit Log'
        verbose_name_plural = 'User Audit Logs'
        ordering = ['-timestamp']

# model to record ip address and remote ip address for security purposes
class IpAddressLogging(models.Model):
    timestamp = models.DateTimeField(
        auto_now_add=True,
        help_text='Timestamp of the action'
    )
    ip_address = models.TextField(
        null=True,
        blank=True
    )
    remote_ip_address = models.TextField(
        null=True,
        blank=True
    )
    referrer = models.TextField(
        null=True,
        blank=True
    )
    user_agent = models.TextField(
        null=True,
        blank=True
    )
    
    def __str__(self):
        return f"{self.ip_address} - {self.timestamp}"
    
    class Meta:
        verbose_name = 'IP Address Logging'
        verbose_name_plural = 'IP Address Loggings'
        ordering = ['-timestamp']
