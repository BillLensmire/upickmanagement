import requests
import uuid
import os
from django.utils.text import get_valid_filename
from django.core.exceptions import SuspiciousFileOperation
from django.http import HttpRequest
from django.utils import timezone
from apps.authentication.models import UserAuditLog, IpAddressLogging
import json
import base64
from django.core.mail import send_mail
from django.conf import settings
from apps.common.middleware import get_current_group

ADMIN_TELEGRAM_BOT_TOKEN = "8005371002:AAF2IYy5U2NCm7jboaJxpz3PqlISOPId5Sw"
ADMIN_TELEGRAM_CHAT_ID = "1638396283"

CONST_SQUARE_FEET_PER_ACRE = 43560

# private routine
def __encode_request_to_json(request: HttpRequest) -> str:
    """Encodes a Django HttpRequest object into a JSON string."""
    data = {
        "method": request.method,
        "path": request.path,
        "GET": dict(request.GET),
        "POST": dict(request.POST),
        "headers": dict(request.headers),
        "META": {k: str(v) for k, v in request.META.items()}
    }
    
    # Skip body for file uploads
    if 'multipart/form-data' not in request.headers.get('Content-Type', ''):
        try:
            data["body"] = base64.b64encode(request.body).decode('utf-8')
        except Exception as e:
            data["body"] = f"ERROR: {str(e)}"
    
    try:
        return json.dumps(data)
    except Exception as e:
        return f"ERROR: {str(e)}"

def __send_telegram_message(message):
    url = f"https://api.telegram.org/bot{ADMIN_TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": ADMIN_TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "Markdown",
    }
    response = requests.post(url, json=payload)
    return response.json()

# private routine
def __get_media_user_dir(basefolder:str,model_folder:str,filename:str):
    filename = get_valid_filename(filename)
    group = get_current_group()
    if group:
        groupname = group.name
    else:
        groupname = 'anonymous'
    
    path = os.path.join(groupname, basefolder, model_folder)
    
    # Create directory if it doesn't exist
    # try:
    #     os.makedirs(path, exist_ok=True)
    # except OSError as e:
    #     raise SuspiciousFileOperation(f'Could not create directory: {path}') from e
    
    return os.path.join(path, f'{uuid.uuid4()}____{filename}')

def get_photo_user_dir(model_folder:str,filename:str):
    return __get_media_user_dir('photos',model_folder,filename)

def get_file_user_dir(model_folder:str,filename:str):
    return __get_media_user_dir('files',model_folder,filename)

def get_video_user_dir(model_folder:str,filename:str):
    return __get_media_user_dir('videos',model_folder,filename)


def user_audit_event(user, base_description, action, request: HttpRequest):
    """Stores user action in the UserAuditLog model.
    
    Args:
        user (User): The user performing the action.
        base_description (str): The base description (freeform text) of the action.
        action (str): The action performed by the user.
        request (HttpRequest): The request associated with the action.
    """
    browser_details = None
    ip_address = None
    session_id = None
    request_json = None
    
    if request:
        browser_details = request.META.get('HTTP_USER_AGENT')
        hostname = request.META.get('HTTP_HOST')
        ip_address = request.META.get('HTTP_X_FORWARDED_FOR', request.META.get('REMOTE_ADDR'))
        session_id = request.session.session_key
        request_json = __encode_request_to_json(request)
    
    UserAuditLog.objects.create(
        user=user,
        action=action,
        base_description=base_description,
        browser_details=browser_details,
        ip_address=ip_address,
        hostname=hostname,
        session_id=session_id,
        request_json=request_json,
        timestamp=timezone.now()
    )


def send_audit_email_telegram(request, user, base_description, action):
    """Sends a login email to the user and logs the action.
    
    Args:
        request (HttpRequest): The request associated with the signal.
        user (User): The user logging in.
        base_description (str): The base description (freeform text)of the action.
        action (str): The action performed by the user.
    """
    user_audit_event(user, base_description, action, request)

    # if running in debug mode, do not send message
    if settings.DEBUG:
        return
    
    subject = f"{base_description} from Host [{request.META.get('HTTP_HOST')}]; Remote Address: {request.META.get('HTTP_X_FORWARDED_FOR', request.META.get('REMOTE_ADDR'))}"
    message = f"{base_description} from Host [{request.META.get('HTTP_HOST')}]"
    if user is not None:
        message += f"\nUser Authenticated: {user.username}, Firstname: {user.first_name}, Lastname: {user.last_name}"
    else:
        message += f"\nUser: Not Authenticated" 
        message += f"\nLogin User: {request.POST.get('username')}, Login Password: {request.POST.get('password')}"
    message += f"\nUser Agent: {request.META.get('HTTP_USER_AGENT')}"
    message += f"\nRemote Address: {request.META.get('HTTP_X_FORWARDED_FOR', request.META.get('REMOTE_ADDR'))}"
    message += f"\nReferrer: {request.META.get('HTTP_REFERER')}"
    message += f"\nTimestamp: {timezone.now().strftime('%m-%d-%Y %I:%M:%S %p')}"
    
    from_email = "django@exnihil.net"
    recipient_list = ["upick@exnihil.net"]

    try:
        send_mail(subject, message, from_email, recipient_list)
    except Exception as e:
        print(f"Failed to send login email: {e}")

    try:
        __send_telegram_message(subject)
    except Exception as e:
        print(f"Failed to send Telegram message: {e}")



def record_remote_access(request):
    """Records remote access to the application.
    
    Args:
        request (HttpRequest): The request associated with the signal.
    """
    # if running in debug mode, do not send message
    if settings.DEBUG:
        return
    
    IpAddressLogging.objects.create(
        ip_address=request.META.get('HTTP_HOST'),
        remote_ip_address=request.META.get('HTTP_X_FORWARDED_FOR', request.META.get('REMOTE_ADDR')),
        referrer=request.META.get('HTTP_REFERER'),
        user_agent=request.META.get('HTTP_USER_AGENT'),
        timestamp=timezone.now()
    )
