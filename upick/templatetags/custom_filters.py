from django import template
from urllib.parse import quote_plus

register = template.Library()

@register.filter(name='add_class')
def add_class(value, arg):
    return value.as_widget(attrs={'class': arg})

@register.filter
def remove_uuid(value):
    return value.replace('files/', '').split('____')[-1]

@register.filter
def google_maps_url(client):
    """Generate a Google Maps URL for a client's address."""
    address_parts = []
    
    if hasattr(client, 'street_address') and client.street_address:
        address_parts.append(client.street_address)
    if hasattr(client, 'city') and client.city:
        address_parts.append(client.city)
    if hasattr(client, 'state_province') and client.state_province:
        address_parts.append(client.state_province)
    if hasattr(client, 'postal_code') and client.postal_code:
        address_parts.append(client.postal_code)
    if hasattr(client, 'country') and client.country:
        address_parts.append(client.country)
    
    if not address_parts:
        return ''
    
    address_string = ', '.join(address_parts)
    encoded_address = quote_plus(address_string)
    return f'https://www.google.com/maps/search/?api=1&query={encoded_address}'
