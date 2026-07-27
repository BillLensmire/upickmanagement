from django.contrib.auth.signals import user_logged_in, user_login_failed, user_logged_out
from django.dispatch import receiver
from apps.common.utils import send_audit_email_telegram
from apps.authentication.models import UserAuditLog

@receiver(user_logged_in)
def send_login_email(sender, request, user, **kwargs):
    base_description = f"User [{user.username}] Logged In"
    send_audit_email_telegram(request, user, base_description, UserAuditLog.UserAuditAction.LOGGED_IN)

@receiver(user_login_failed)
def log_failed_login(sender, credentials, request, **kwargs):
    base_description = f"Failed login attempt"
    send_audit_email_telegram(request, None, base_description, UserAuditLog.UserAuditAction.FAILED_LOGIN)

@receiver(user_logged_out)
def send_logout_email(sender, request, user, **kwargs):
    base_audit_description = "User logged out."
    send_audit_email_telegram(request, user, base_audit_description, UserAuditLog.UserAuditAction.LOGGED_OUT)

# @receiver(user_password_changed)
# def send_password_changed_email(sender, request, user, **kwargs):
#     store_user_action(user, 'PASSWORD_CHANGED', request)

# @receiver(user_password_reset)
# def send_password_reset_email(sender, request, user, **kwargs):
#     store_user_action(user, 'PASSWORD_RESET', request)

# @receiver(user_pre_save)
# def log_pre_save(sender, instance, **kwargs):
#     store_user_action(instance, 'PRE_SAVE', None)

# @receiver(user_post_save)
# def log_post_save(sender, instance, **kwargs):
#     store_user_action(instance, 'POST_SAVE', None)

# @receiver(user_pre_delete)
# def log_pre_delete(sender, instance, **kwargs):
#     store_user_action(instance, 'PRE_DELETE', None)

# @receiver(user_post_delete)
# def log_post_delete(sender, instance, **kwargs):
#     store_user_action(instance, 'POST_DELETE', None)

# @receiver(user_session_start)
# def log_session_start(sender, request, user, **kwargs):
#     store_user_action(user, 'SESSION_START', request)

# @receiver(user_session_end)
# def log_session_end(sender, request, user, **kwargs):
#     store_user_action(user, 'SESSION_END', request)
