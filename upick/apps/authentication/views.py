from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from django.core.exceptions import SuspiciousOperation
from apps.authentication.models import UserAuditLog
from apps.common.utils import send_audit_email_telegram, record_remote_access


def validate_redirect_url(url):
    """Validate redirect URL to prevent open redirect attacks."""
    print(f"DEBUG: Validating redirect URL: '{url}'")  # Debug print
    
    if not url:
        return 'home'
    
    # If it's a URL name (like 'home'), resolve it to the actual URL
    if url in ['home', '/'] or not url.startswith('/'):
        try:
            from django.urls import reverse
            if url == 'home':
                resolved_url = reverse('home')
                print(f"DEBUG: Resolved 'home' to: '{resolved_url}'")  # Debug print
                return resolved_url
            else:
                # Try to resolve other URL names
                resolved_url = reverse(url)
                print(f"DEBUG: Resolved URL name '{url}' to: '{resolved_url}'")  # Debug print
                return resolved_url
        except:
            print(f"DEBUG: Could not resolve URL name '{url}', treating as suspicious")  # Debug print
            pass
    
    # Get allowed hosts from settings
    from django.conf import settings
    allowed_hosts = getattr(settings, 'ALLOWED_HOSTS', ['localhost', '127.0.0.1'])
    print(f"DEBUG: Allowed hosts: {allowed_hosts}")  # Debug print
    
    # Check if URL is relative (most secure)
    if url.startswith('/'):
        print(f"DEBUG: URL is relative, returning: '{url}'")  # Debug print
        return url
    
    # Check if it's an absolute URL with allowed host (including port)
    for host in allowed_hosts:
        # Check both with and without port
        if url.startswith(f'http://{host}/') or url.startswith(f'https://{host}/'):
            print(f"DEBUG: URL matches allowed host with slash: '{url}'")  # Debug print
            return url
        # Also check with common ports
        if url.startswith(f'http://{host}:') or url.startswith(f'https://{host}:'):
            print(f"DEBUG: URL matches allowed host with port: '{url}'")  # Debug print
            return url
    
    # If we get here, it's suspicious
    print(f"DEBUG: URL flagged as suspicious: '{url}'")  # Debug print
    raise SuspiciousOperation(f"Suspicious redirect URL: {url}")


def login_view(request):
    if request.user.is_authenticated:
        base_audit_description = "User: %s Previously logged in" % request.user.username
        send_audit_email_telegram(request, request.user, base_audit_description, UserAuditLog.UserAuditAction.LOGGED_IN)
        return redirect('home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            # no need to audit log here, the signal will handle it
            login(request, user)
            
            # Validate redirect URL to prevent open redirect
            next_url = request.POST.get('next') or request.GET.get('next', 'home')
            print(f"DEBUG: login_view - next_url from POST/GET: '{next_url}'")  # Debug print
            try:
                safe_next_url = validate_redirect_url(next_url)
                print(f"DEBUG: login_view - safe_next_url returned: '{safe_next_url}'")  # Debug print
            except SuspiciousOperation as e:
                # Log the suspicious URL for debugging
                import logging
                logger = logging.getLogger('authentication')
                logger.warning(f"Invalid redirect URL detected: {next_url} - {e}")
                safe_next_url = 'home'
                messages.warning(request, 'Redirect URL was not valid.')
            
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect(safe_next_url)
        else:
            # no need to audit log here, the signal will handle it
            messages.error(request, 'Invalid username or password.')
    else:
        base_audit_description = "User: unknown Loaded Login Page"
        send_audit_email_telegram(request, None, base_audit_description, UserAuditLog.UserAuditAction.VIEWED_LOGIN_PAGE)
        record_remote_access(request)

    context = {
        'page_app': 'authentication',
        'page_name': 'auth',
        'page_action': 'login'
    }
    return render(request, 'authentication/login.html', context)

@login_required
def logout_view(request):
    # no need to audit log here, the signal will handle it
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('authentication:login')
