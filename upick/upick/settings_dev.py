"""
Demo settings for the upick Manager application.
"""
from .settings import *

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

# Database
# Use SQLite in production
DATABASES['default'] = DATABASES['production']

# Allow cookies over HTTP for development
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
SECURE_SSL_REDIRECT = False
