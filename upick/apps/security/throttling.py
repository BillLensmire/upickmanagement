"""
Django REST Framework throttling classes for API rate limiting
"""

from rest_framework.throttling import BaseThrottle, SimpleRateThrottle
from rest_framework import HTTP_HEADER_ENCODING
from django.core.cache import cache
from django.utils import timezone
import logging


class AuthenticatedUserRateThrottle(SimpleRateThrottle):
    """
    Throttle for authenticated API users - more generous limits
    """
    scope = 'authenticated_user'
    
    def get_cache_key(self, request, view):
        if request.user.is_authenticated:
            ident = request.user.pk
        else:
            ident = self.get_ident(request)
        
        return f'throttle_{self.scope}_{ident}'

    def get_rate(self):
        return '1000/min'  # 1000 requests per minute for authenticated users


class AnonymousUserRateThrottle(SimpleRateThrottle):
    """
    Throttle for anonymous API users - stricter limits
    """
    scope = 'anonymous_user'
    
    def get_cache_key(self, request, view):
        return f'throttle_{self.scope}_{self.get_ident(request)}'

    def get_rate(self):
        return '100/min'  # 100 requests per minute for anonymous users


class ExpensiveOperationThrottle(SimpleRateThrottle):
    """
    Throttle for expensive operations (bulk operations, exports, etc.)
    """
    scope = 'expensive_operation'
    
    def get_cache_key(self, request, view):
        if request.user.is_authenticated:
            ident = request.user.pk
        else:
            ident = self.get_ident(request)
        
        return f'throttle_{self.scope}_{ident}'

    def get_rate(self):
        return '10/min'  # 10 requests per minute for expensive operations


class AuthEndpointThrottle(SimpleRateThrottle):
    """
    Throttle for authentication endpoints (login, etc.)
    """
    scope = 'auth_endpoint'
    
    def get_cache_key(self, request, view):
        ident = self.get_ident(request)
        return f'throttle_{self.scope}_{ident}'

    def get_rate(self):
        return '5/5min'  # 5 requests per 5 minutes for auth endpoints


class BurstRateThrottle(BaseThrottle):
    """
    Custom throttle that allows short bursts but limits sustained requests
    """
    
    def __init__(self):
        self.history = []
        self.logger = logging.getLogger('security.throttling')
    
    def allow_request(self, request, view):
        if request.user.is_authenticated:
            # Allow 100 requests per minute with bursts of up to 20
            max_requests = 100
            burst_limit = 20
            duration = 60
        else:
            # Allow 30 requests per minute with bursts of up to 10
            max_requests = 30
            burst_limit = 10
            duration = 60
        
        ident = self.get_ident(request)
        key = f'burst_throttle_{ident}'
        
        # Get request history from cache
        self.history = cache.get(key, [])
        
        now = timezone.now().timestamp()
        
        # Remove old requests outside the time window
        self.history = [timestamp for timestamp in self.history if now - timestamp < duration]
        
        # Check if we're allowing a burst
        if len(self.history) < burst_limit:
            # Allow the request
            self.history.append(now)
            cache.set(key, self.history, duration)
            return True
        
        # Check sustained rate limit
        if len(self.history) >= max_requests:
            self.logger.warning(f"Burst rate limit exceeded for {ident}: {len(self.history)} requests")
            return False
        
        # Allow the request
        self.history.append(now)
        cache.set(key, self.history, duration)
        return True
    
    def wait(self):
        """
        Returns the recommended next request time in seconds.
        """
        if not self.history:
            return 0
        
        # Return time until the oldest request expires
        oldest_request = min(self.history)
        return max(0, 60 - (timezone.now().timestamp() - oldest_request))
    
    def get_ident(self, request):
        """
        Returns a unique identifier for the request.
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        
        if request.user.is_authenticated:
            return f"user_{request.user.pk}_{ip}"
        return f"anon_{ip}"
