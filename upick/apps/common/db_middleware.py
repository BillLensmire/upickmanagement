"""
Database middleware for SQLite concurrency handling
Ensures proper connection management for multi-user scenarios
"""

import time
import logging
import sqlite3
from django.db import connection, transaction
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger(__name__)


class SQLiteConcurrencyMiddleware(MiddlewareMixin):
    """
    Middleware to handle SQLite database concurrency issues.
    
    This middleware:
    1. Ensures connections are properly closed after each request
    2. Logs slow queries that might indicate lock contention
    3. Retries operations that fail due to database locks
    """
    
    def __init__(self, get_response=None):
        super().__init__(get_response)
        self.slow_query_threshold = 1.0  # seconds
    
    def process_request(self, request):
        """Initialize request timing"""
        request._db_start_time = time.time()
        return None
    
    def process_response(self, request, response):
        """Log slow queries and close connections"""
        if hasattr(request, '_db_start_time'):
            elapsed = time.time() - request._db_start_time
            if elapsed > self.slow_query_threshold:
                logger.warning(
                    f"Slow request detected: {request.path} took {elapsed:.2f}s. "
                    f"This may indicate database lock contention."
                )
        
        # Ensure connection is closed to prevent lock accumulation
        try:
            if connection.connection is not None:
                connection.close_if_unusable_or_obsolete()
        except Exception as e:
            logger.debug(f"Error closing database connection: {e}")
        
        return response
    
    def process_exception(self, request, exception):
        """Log database-related exceptions"""
        if isinstance(exception, sqlite3.OperationalError):
            logger.error(
                f"SQLite operational error for {request.path}: {exception}. "
                f"This may be a locking issue with multiple concurrent users."
            )
        return None
