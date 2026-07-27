from django import template
from django.db import connection
import os

register = template.Library()

@register.simple_tag(name='get_current_db_name')
def get_current_db_name():
    """
    Returns the name of the currently active database.
    """
    return os.path.basename(connection.settings_dict['NAME'])
