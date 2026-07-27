"""
Production settings for the upick Manager application.
"""
from .settings import *
import os

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.environ['DJANGO_SECRET_KEY']

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = False

# Add your domain name(s) here
ALLOWED_HOSTS = ['localhost', '127.0.0.1']

# Database
# Use SQLite in production
DATABASES = {
    'production': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'production.sqlite3',
        "OPTIONS": {
            "timeout": 30,  #
            "transaction_mode": "IMMEDIATE",  #
            "init_command": (
                "PRAGMA journal_mode=WAL;"  #
                "PRAGMA synchronous=NORMAL;"  #
                "PRAGMA foreign_keys=ON;"  #
                "PRAGMA temp_store=MEMORY;"  #
                "PRAGMA mmap_size=134217728;"  #
                "PRAGMA journal_size_limit=67108864;"  #
                "PRAGMA cache_size=-20000;"  #
            ),
        },
    }
}
DATABASES['default'] = DATABASES['production']

# Security settings
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_BROWSER_XSS_FILTER = True
X_FRAME_OPTIONS = 'DENY'

# Static and media files
STATIC_ROOT = '/var/www/upickmanagement/upick/staticfiles'
MEDIA_ROOT = '/var/www/upickmanagement/upick/media'

# Logging configuration
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': os.path.join(BASE_DIR, 'logs', 'django_error.log'),
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'ERROR',
            'propagate': True,
        },
        'apps.common.middleware.security_headers_middleware': {
            'handlers': ['file'],
            'level': 'WARNING',
            'propagate': True,
        },
    },
}

# Ensure the logs directory exists
os.makedirs(os.path.join(BASE_DIR, 'logs'), exist_ok=True)