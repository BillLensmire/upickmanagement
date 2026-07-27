"""
Security template filters for XSS protection and input validation
"""

from django import template
from django.utils.html import escape
from django.utils.safestring import mark_safe
import bleach
import re

register = template.Library()


@register.filter
def safe_form_field(field):
    """
    Safely render form fields without bypassing XSS protection
    This replaces the unsafe |safe filter usage
    """
    # Get the field's rendered HTML without using |safe
    field_html = str(field)
    
    # Additional sanitization for any remaining unsafe content
    # Allow only safe HTML attributes and tags for form fields
    allowed_tags = ['input', 'select', 'textarea', 'option', 'optgroup', 'label']
    allowed_attributes = {
        '*': ['type', 'name', 'id', 'class', 'value', 'placeholder', 'required', 
              'disabled', 'readonly', 'multiple', 'size', 'maxlength', 'min', 'max',
              'step', 'pattern', 'autocomplete', 'autofocus', 'form', 'for'],
        'select': ['multiple'],
        'textarea': ['rows', 'cols', 'wrap'],
        'option': ['value', 'selected', 'disabled'],
        'optgroup': ['label', 'disabled'],
    }
    
    # Use bleach to clean the HTML
    clean_html = bleach.clean(
        field_html,
        tags=allowed_tags,
        attributes=allowed_attributes,
        strip=True
    )
    
    return mark_safe(clean_html)


@register.filter
def sanitize_user_input(value):
    """
    Sanitize user input for display while preserving safe formatting
    """
    if not value:
        return ''
    
    # Convert to string if not already
    if not isinstance(value, str):
        value = str(value)
    
    # Basic HTML escaping first
    escaped = escape(value)
    
    # Allow limited safe formatting
    # Convert line breaks to <br> tags
    escaped = escaped.replace('\n', '<br>')
    
    # Allow basic emphasis (convert markdown-like syntax)
    escaped = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', escaped)
    escaped = re.sub(r'\*(.*?)\*', r'<em>\1</em>', escaped)
    
    return mark_safe(escaped)


@register.filter
def sanitize_json(value):
    """
    Safely render JSON data for JavaScript
    """
    import json
    
    if value is None:
        return 'null'
    
    try:
        # Convert to JSON string and escape for JavaScript
        json_str = json.dumps(value)
        # Escape for HTML context
        escaped = escape(json_str)
        return mark_safe(escaped)
    except (TypeError, ValueError):
        return 'null'


@register.filter
def safe_css(value):
    """
    Safely render CSS values
    """
    if not value:
        return ''
    
    if not isinstance(value, str):
        value = str(value)
    
    # Remove dangerous CSS content
    dangerous_patterns = [
        r'javascript:',
        r'expression\s*\(',
        r'@import',
        r'binding\s*\(',
        r'<script',
        r'</script',
    ]
    
    for pattern in dangerous_patterns:
        value = re.sub(pattern, '', value, flags=re.IGNORECASE)
    
    # Remove any remaining URL() with non-http protocols
    value = re.sub(r'url\s*\(\s*[^h][^t][^t][^p][^\)]*\)', '', value, flags=re.IGNORECASE)
    
    return escape(value)


@register.filter
def safe_url(value):
    """
    Safely render URLs, preventing javascript: and other dangerous protocols
    """
    if not value:
        return '#'
    
    if not isinstance(value, str):
        value = str(value)
    
    # Check for dangerous protocols
    dangerous_protocols = ['javascript:', 'data:', 'vbscript:', 'file:', 'ftp:']
    
    for protocol in dangerous_protocols:
        if value.lower().startswith(protocol):
            return '#'
    
    # Only allow http, https, mailto, and relative URLs
    allowed_protocols = ['http://', 'https://', 'mailto:', '/', '#', '?']
    
    if not any(value.lower().startswith(protocol) for protocol in allowed_protocols):
        return '#'
    
    return escape(value)


@register.filter
def limit_length(value, max_length=100):
    """
    Limit text length and add ellipsis if needed
    """
    if not value:
        return ''
    
    if not isinstance(value, str):
        value = str(value)
    
    if len(value) <= max_length:
        return escape(value)
    
    return escape(value[:max_length]) + '...'


@register.simple_tag
def csrf_token_html():
    """
    Generate CSRF token HTML safely
    """
    from django.template.context_processors import csrf
    from django.template import RequestContext
    
    # This should be used in template context where request is available
    return '<input type="hidden" name="csrfmiddlewaretoken" value="{{ csrf_token }}">'


@register.filter
def escape_js(value):
    """
    Escape values for use in JavaScript context
    """
    if not value:
        return ''
    
    if not isinstance(value, str):
        value = str(value)
    
    # Escape for JavaScript
    value = value.replace('\\', '\\\\')
    value = value.replace('"', '\\"')
    value = value.replace("'", "\\'")
    value = value.replace('\n', '\\n')
    value = value.replace('\r', '\\r')
    value = value.replace('\t', '\\t')
    
    return mark_safe(value)
