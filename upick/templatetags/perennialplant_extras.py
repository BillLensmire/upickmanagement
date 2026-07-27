from django import template
from datetime import datetime
from decimal import Decimal

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """
    Gets an item from a dictionary or list using the specified key.
    This is useful for accessing items in lists or dictionaries where Django templates
    don't allow direct square bracket notation.
    """
    if isinstance(dictionary, list):
        try:
            return dictionary[int(key)]
        except (IndexError, ValueError):
            return None
    elif isinstance(dictionary, dict):
        return dictionary.get(key)
    else:
        return None

@register.filter
def format_month_day(date):
    """
    Formats a date to show only month and day (MM/DD) format.
    """
    if date:
        if isinstance(date, str):
            try:
                date = datetime.strptime(date, '%Y-%m-%d')
            except ValueError:
                return date
        return date.strftime('%m/%d')
    return ''

@register.filter
def multiply(value, arg):
    """
    Multiplies the given value by the argument.
    Works with floats, integers, and Decimal types.
    """
    try:
        return float(value) * float(arg)
    except (ValueError, TypeError):
        return 0

@register.filter
def divide(value, arg):
    """
    Divides the given value by the argument.
    Works with floats, integers, and Decimal types.
    """
    try:
        if float(arg) == 0:
            return 0
        return float(value) / float(arg)
    except (ValueError, TypeError):
        return 0
