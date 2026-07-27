#!/usr/bin/env python
"""
Standalone script to send weather alert emails via cron.
This wraps the Django management command for use outside of Django's manage.py.

Usage:
    python send_weather_email_alerts.py
    
Cron example:
    */30 * * * * cd /path/to/upick && /path/to/.venv/bin/python send_weather_email_alerts.py >> /var/log/weather_alerts.log 2>&1
"""
import os
import sys
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'upick.settings')

# Add the project directory to the path
project_dir = os.path.dirname(os.path.abspath(__file__))
if project_dir not in sys.path:
    sys.path.insert(0, project_dir)

django.setup()

from django.core.management import call_command


if __name__ == '__main__':
    call_command('send_weather_alerts')
