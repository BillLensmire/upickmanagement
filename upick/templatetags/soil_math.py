from django import template
from decimal import Decimal

register = template.Library()

@register.filter
def div(value, arg):
    """
    Divides the value by the argument
    """
    try:
        return float(value) / float(arg)
    except (ValueError, ZeroDivisionError):
        return 0

@register.filter
def mul(value, arg):
    """
    Multiplies the value by the argument
    """
    try:
        return float(value) * float(arg)
    except ValueError:
        return 0

@register.filter
def convert_inches_to_feet(value):
    """
    Converts inches to feet
    """
    try:
        return float(value) / 12.0
    except ValueError:
        return 0

@register.filter
def calculate_bed_area(width_inches, length_feet):
    """
    Calculates bed area in square feet from width in inches and length in feet
    """
    try:
        width_feet = float(width_inches) / 12.0
        return width_feet * float(length_feet)
    except ValueError:
        return 0

@register.filter
def calculate_amount_per_sqft(quantity, area):
    """
    Calculates amount per square foot
    """
    try:
        return float(quantity) / float(area)
    except (ValueError, ZeroDivisionError):
        return 0

@register.filter
def calculate_amount_needed(amount_per_sqft, bed_area):
    """
    Calculates total amount needed for a bed
    """
    try:
        return float(amount_per_sqft) * float(bed_area)
    except ValueError:
        return 0
