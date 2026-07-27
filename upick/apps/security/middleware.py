"""
Security middleware for Django application
Provides additional security hardening beyond Django's built-in middleware
"""

import re
import time
import logging
from collections import defaultdict, deque
from django.core.exceptions import SuspiciousOperation
from django.http import HttpResponseForbidden, HttpResponse
from django.conf import settings
from django.utils.deprecation import MiddlewareMixin
from django.contrib.auth.models import AnonymousUser
from rest_framework import status


class SecurityHeadersMiddleware(MiddlewareMixin):
    """
    Add additional security headers to HTTP responses
    """
    
    def process_response(self, request, response):
        # Add security headers
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options'] = 'DENY'
        response['X-XSS-Protection'] = '1; mode=block'
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        response['Permissions-Policy'] = 'geolocation=(), microphone=(), camera=()'
        
        # Remove server information if it exists
        if 'Server' in response:
            del response['Server']
        
        return response


class RateLimitMiddleware(MiddlewareMixin):
    """
    Enhanced rate limiting with different limits for API endpoints vs regular requests
    """
    
    # Rate limit configuration
    RATE_LIMITS = {
        # Regular requests
        'default': {
            'requests': 500,  # requests per minute (increased for normal browsing with static files)
            'window': 60,     # time window in seconds
        },
        # API endpoints for authenticated users
        'api_authenticated': {
            'requests': 1000,  # requests per minute
            'window': 60,      # time window in seconds
        },
        # API endpoints for anonymous users
        'api_anonymous': {
            'requests': 200,   # requests per minute
            'window': 60,      # time window in seconds
        },
        # Expensive operations (bulk updates, exports, etc.)
        'api_expensive': {
            'requests': 20,    # requests per minute
            'window': 60,      # time window in seconds
        },
        # Authentication endpoints (login, etc.)
        'auth': {
            'requests': 30,    # requests per minute (increased from 5)
            'window': 300,     # 5 minute window
        },
    }
    
    def __init__(self, get_response):
        self.get_response = get_response
        # Use defaultdict for automatic initialization
        self.request_counts = defaultdict(lambda: defaultdict(deque))
        self.logger = logging.getLogger('security.middleware.ratelimit')
        super().__init__(get_response)
    
    def process_request(self, request):
        # Get client IP and user info
        ip = self.get_client_ip(request)
        user_id = self.get_user_identifier(request)
        current_time = time.time()
        
        # Determine rate limit category
        category = self.get_rate_limit_category(request)
        
        # Get rate limit configuration
        rate_limit_config = self.RATE_LIMITS[category]
        max_requests = rate_limit_config['requests']
        window_size = rate_limit_config['window']
        cutoff_time = current_time - window_size
        
        # Clean old entries for this IP and category
        if ip in self.request_counts and category in self.request_counts[ip]:
            # Remove timestamps older than the cutoff time
            timestamps = self.request_counts[ip][category]
            while timestamps and timestamps[0] <= cutoff_time:
                timestamps.popleft()
        else:
            # Initialize if not exists
            self.request_counts[ip][category] = deque()
        
        # Add current request timestamp
        self.request_counts[ip][category].append(current_time)
        
        # Check rate limit
        current_count = len(self.request_counts[ip][category])
        if current_count > max_requests:
            self.logger.warning(
                f"Rate limit exceeded for IP {ip}, user {user_id}, "
                f"category {category}: {current_count}/{max_requests}"
            )
            
            # Return appropriate response
            response = HttpResponse(
                "Rate limit exceeded. Please try again later.",
                status=429  # HTTP 429 Too Many Requests
            )
            response['Retry-After'] = str(window_size)
            response['X-RateLimit-Limit'] = str(max_requests)
            response['X-RateLimit-Remaining'] = '0'
            response['X-RateLimit-Reset'] = str(int(current_time + window_size))
            return response
        
        # Add rate limit info to request for response processing
        request.rate_limit_info = {
            'limit': max_requests,
            'remaining': max_requests - current_count,
            'reset': int(current_time + window_size)
        }
    
    def process_response(self, request, response):
        """Add rate limit headers to successful responses"""
        if hasattr(request, 'rate_limit_info') and response.status_code < 400:
            response['X-RateLimit-Limit'] = str(request.rate_limit_info['limit'])
            response['X-RateLimit-Remaining'] = str(request.rate_limit_info['remaining'])
            response['X-RateLimit-Reset'] = str(request.rate_limit_info['reset'])
        
        return response
    
    def get_rate_limit_category(self, request):
        """Determine the rate limit category based on request characteristics"""
        path = request.path.lower()
        
        # Authentication endpoints
        if '/login' in path or '/auth/' in path or '/api/auth' in path:
            return 'auth'
        
        # API endpoints
        if '/api/' in path:
            # Check if user is authenticated
            if hasattr(request, 'user') and not isinstance(request.user, AnonymousUser):
                # Expensive operations for authenticated users
                if any(keyword in path for keyword in ['/bulk', '/export', '/import', '/delete']):
                    return 'api_expensive'
                return 'api_authenticated'
            else:
                return 'api_anonymous'
        
        # Default category
        return 'default'
    
    def get_client_ip(self, request):
        """Get the client IP address, considering proxies"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def get_user_identifier(self, request):
        """Get user identifier for logging"""
        if hasattr(request, 'user') and not isinstance(request.user, AnonymousUser):
            return f"user:{request.user.id}"
        return "anonymous"


class InputValidationMiddleware(MiddlewareMixin):
    """
    Validate input for common attack patterns
    """
    
    # Patterns for common attacks (more specific to reduce false positives)
    SUSPICIOUS_PATTERNS = [
        r'<script[^>]*>.*?</script>',  # XSS - keep this one
        r'javascript\s*:',              # JavaScript protocol - more specific
        r'on\w+\s*=\s*["\']',         # Event handlers with quotes - more specific
        r'union\s+all\s+select',       # SQL injection - more specific
        r'drop\s+table\s+\w+',         # SQL injection - more specific
        r'insert\s+into\s+\w+',       # SQL injection - more specific
        r'delete\s+from\s+\w+',        # SQL injection - more specific
        r'exec\s*\(\s*["\']',          # Command injection - more specific
        r'system\s*\(\s*["\']',        # Command injection - more specific
        r'\.\./\.\./',                 # Directory traversal - more specific
        r'%2e%2e%2f%2e%2e%2f',        # URL encoded traversal - more specific
    ]
    
    def process_request(self, request):
        # Skip validation for research forms (they may contain legitimate technical content)
        if request.path.startswith('/research/'):
            return None
        
        # Check GET parameters
        for key, value in request.GET.items():
            if self.contains_suspicious_content(value):
                raise SuspiciousOperation(f"Suspicious content in GET parameter '{key}'")
        
        # Check POST parameters
        for key, value in request.POST.items():
            if self.contains_suspicious_content(value):
                raise SuspiciousOperation(f"Suspicious content in POST parameter '{key}'")
        
        # Check headers (but skip cookies as they are system-generated)
        for key, value in request.META.items():
            if key.startswith('HTTP_') and key != 'HTTP_COOKIE' and self.contains_suspicious_content(value):
                raise SuspiciousOperation(f"Suspicious content in header '{key}'")
    
    def contains_suspicious_content(self, value):
        """Check if value contains suspicious patterns"""
        if not isinstance(value, str):
            return False
        
        value_lower = value.lower()
        for pattern in self.SUSPICIOUS_PATTERNS:
            if re.search(pattern, value_lower, re.IGNORECASE):
                return True
        return False


class SessionSecurityMiddleware(MiddlewareMixin):
    """
    Enhance session security
    """
    
    def process_request(self, request):
        # Regenerate session ID for authenticated users periodically
        if hasattr(request, 'user') and request.user.is_authenticated:
            session_age = time.time() - request.session.get('session_start', time.time())
            
            # Regenerate session ID every 7 days
            if session_age > 604800:  # 7 days
                request.session.cycle_key()
                request.session['session_start'] = time.time()
        else:
            # Set session start time for new sessions
            if 'session_start' not in request.session:
                request.session['session_start'] = time.time()


class ContentTypeValidationMiddleware(MiddlewareMixin):
    """
    Validate content types for POST requests
    """
    
    def process_request(self, request):
        if request.method == 'POST':
            content_type = (request.content_type or '').strip().lower()
            
            # Allow common content types
            allowed_types = [
                'application/x-www-form-urlencoded',
                'multipart/form-data',
                'application/json',
                'text/plain'
            ]
            
            if not content_type:
                return
            
            if not any(allowed_type in content_type for allowed_type in allowed_types):
                raise SuspiciousOperation(f"Invalid content type: {content_type}")


class FileUploadSecurityMiddleware(MiddlewareMixin):
    """
    Security checks for file uploads
    """
    
    DANGEROUS_EXTENSIONS = [
        '.php', '.php3', '.php4', '.php5', '.phtml',
        '.asp', '.aspx', '.jsp', '.py', '.rb', '.pl',
        '.sh', '.bat', '.cmd', '.exe', '.com', '.scr',
        '.pif', '.vbs', '.js', '.jar', '.app', '.deb',
        '.rpm', '.dmg', '.pkg', '.msi', '.tar', '.gz',
        '.zip', '.rar', '.7z', '.bz2'
    ]
    
    def process_request(self, request):
        if request.method == 'POST' and request.FILES:
            for field_name, uploaded_file in request.FILES.items():
                self.validate_file(uploaded_file)
    
    def validate_file(self, uploaded_file):
        """Validate uploaded file for security issues"""
        
        # Check file extension
        file_name = uploaded_file.name.lower()
        for ext in self.DANGEROUS_EXTENSIONS:
            if file_name.endswith(ext):
                raise SuspiciousOperation(f"Dangerous file extension: {ext}")
        
        # Check file size (10MB limit)
        if uploaded_file.size > 10 * 1024 * 1024:
            raise SuspiciousOperation("File too large")
        
        # Check for executable magic numbers
        if self.has_executable_signature(uploaded_file):
            raise SuspiciousOperation("File appears to be executable")
    
    def has_executable_signature(self, uploaded_file):
        """Check if file has executable signature"""
        # Read first few bytes to check for executable signatures
        try:
            chunk = uploaded_file.read(1024)
            uploaded_file.seek(0)  # Reset file pointer
            
            # Common executable signatures
            executable_signatures = [
                b'MZ',      # Windows PE
                b'\x7fELF', # Linux ELF
                b'\xca\xfe\xba\xbe', # Java class
                b'#!/bin/', # Shell script
                b'#!/usr/bin/env', # Shell script
            ]
            
            for signature in executable_signatures:
                if chunk.startswith(signature):
                    return True
        except:
            pass
        
        return False
