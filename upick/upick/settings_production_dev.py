"""
Production settings for the upick Manager application.
"""
from .settings import *
import os

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'default-key-replace-in-production')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

# Add your domain name(s) here
ALLOWED_HOSTS = ['upick.exnihil.net', 'upick.tasteandseegardens.com', 'localhost', '127.0.0.1', 'linux2.local', '192.168.15.211']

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
