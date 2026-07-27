import re
from datetime import datetime, date, time
from django.utils import timezone
from django.utils.dateparse import parse_datetime, parse_date, parse_time
import pytz
import logging

GENERIC_REMINDER_DESCRIPTIONS = {
    'this is a event reminder',
    'this is an event reminder',
}

logger = logging.getLogger(__name__)


class ICSParser:
    """
    Service to parse ICS (iCalendar) files and extract event information
    """
    
    def __init__(self, file_content):
        """
        Initialize parser with file content
        
        Args:
            file_content: String content of the .ics file
        """
        self.content = file_content
        self.events = []
    
    def parse(self):
        """
        Parse the ICS file content and extract events
        
        Returns:
            List of event dictionaries
        """
        try:
            # Split content into lines (preserve leading spaces for line folding)
            lines = self.content.replace('\r\n', '\n').replace('\r', '\n').split('\n')
            
            # Handle line folding (lines starting with space or tab continue the previous line)
            unfolded_lines = []
            current_line = ""
            
            for line in lines:
                if line.startswith(' ') or line.startswith('\t'):
                    # Continuation of previous line
                    current_line += line[1:]
                else:
                    if current_line:
                        unfolded_lines.append(current_line)
                    current_line = line
            
            if current_line:
                unfolded_lines.append(current_line)
            
            # Parse events
            in_event = False
            current_event = {}
            
            for line in unfolded_lines:
                line = line.strip()
                if not line:
                    continue
                    
                if line == 'BEGIN:VEVENT':
                    in_event = True
                    current_event = {}
                elif line == 'END:VEVENT':
                    if in_event and current_event:
                        self.events.append(current_event)
                        current_event = {}
                    in_event = False
                elif in_event and ':' in line:
                    self._parse_event_line(line, current_event)
            
            return self.events
            
        except Exception as e:
            logger.error(f"Error parsing ICS file: {e}")
            raise ValueError(f"Failed to parse calendar file: {e}")
    
    def _parse_event_line(self, line, event):
        """
        Parse a single line within a VEVENT block
        
        Args:
            line: The line to parse
            event: The current event dictionary
        """
        try:
            # Split on first colon
            if ':' not in line:
                return
                
            key_part, value = line.split(':', 1)
            
            # Handle parameters (e.g., DTSTART;TZID=America/New_York:20250112T090000)
            params = {}
            if ';' in key_part:
                key, param_string = key_part.split(';', 1)
                # Parse parameters
                for param in param_string.split(';'):
                    if '=' in param:
                        param_key, param_value = param.split('=', 1)
                        params[param_key.upper()] = param_value
            else:
                key = key_part
            
            key = key.upper()
            
            # Parse different event properties
            if key == 'SUMMARY':
                event['title'] = self._unescape_text(value)
            elif key == 'DESCRIPTION':
                description_text = self._unescape_text(value)
                normalized_description = description_text.strip().lower() if description_text else ''
                # Filter out generic calendar reminder descriptions
                if description_text and normalized_description not in GENERIC_REMINDER_DESCRIPTIONS:
                    # If we already have a description, append this one (multiple DESCRIPTION fields)
                    if 'description' in event and event['description']:
                        # Only append if it's different content
                        if description_text not in event['description']:
                            event['description'] = event['description'] + '\n\n' + description_text
                    else:
                        event['description'] = description_text
            elif key == 'DTSTART':
                event['start_datetime'] = self._parse_datetime(value, params.get('TZID'))
            elif key == 'DTEND':
                event['end_datetime'] = self._parse_datetime(value, params.get('TZID'))
            elif key == 'DUE':
                event['due_datetime'] = self._parse_datetime(value, params.get('TZID'))
            elif key == 'LOCATION':
                location_value = self._unescape_text(value)
                event['location'] = location_value
                # Check if location is a URL (common for virtual meetings)
                if location_value and (location_value.startswith('http://') or location_value.startswith('https://')):
                    event['url'] = location_value
            elif key == 'STATUS':
                event['status'] = value.upper()
            elif key == 'PRIORITY':
                event['priority'] = self._parse_priority(value)
            elif key == 'URL':
                # Only set URL if not already set from LOCATION
                if 'url' not in event:
                    event['url'] = value.strip()
                
        except Exception as e:
            logger.warning(f"Error parsing event line '{line}': {e}")
    
    def _unescape_text(self, text):
        """
        Unescape ICS text (handle \\n, \\, etc.)
        """
        if not text:
            return ""
            
        # Replace escaped characters in the correct order
        # Do backslash first, but be careful with the order
        text = text.replace('\\,', ',')
        text = text.replace('\\;', ';')
        text = text.replace('\\n', '\n')
        text = text.replace('\\N', '\n')
        text = text.replace('\\\\', '\\')
        
        # Only strip leading/trailing whitespace, preserve internal formatting
        return text.strip()
    
    def _parse_datetime(self, dt_string, tzid=None):
        """
        Parse ICS datetime string to Python datetime with proper timezone handling
        
        Args:
            dt_string: ICS datetime string (e.g., 20250112T090000Z or 20250112)
            tzid: Timezone ID from TZID parameter (e.g., America/New_York)
            
        Returns:
            datetime object or None
        """
        if not dt_string:
            return None
            
        try:
            # Handle different datetime formats
            if 'T' in dt_string:
                # Full datetime with time
                if dt_string.endswith('Z'):
                    # UTC time
                    dt_string = dt_string[:-1]
                    dt = datetime.strptime(dt_string, '%Y%m%dT%H%M%S')
                    dt = dt.replace(tzinfo=pytz.UTC)
                    # Convert to current timezone
                    return dt.astimezone(timezone.get_current_timezone())
                else:
                    # Parse the datetime
                    dt = datetime.strptime(dt_string, '%Y%m%dT%H%M%S')
                    
                    if tzid:
                        # Handle timezone if provided
                        try:
                            source_tz = pytz.timezone(tzid)
                            dt = source_tz.localize(dt)
                            # Convert to current timezone
                            return dt.astimezone(timezone.get_current_timezone())
                        except pytz.exceptions.UnknownTimeZoneError:
                            logger.warning(f"Unknown timezone '{tzid}', treating as local time")
                            # Fall back to local timezone
                            return timezone.make_aware(dt)
                    else:
                        # No timezone specified, assume local
                        return timezone.make_aware(dt)
            else:
                # Date only - set to midnight in local timezone
                if len(dt_string) == 8:
                    dt = datetime.strptime(dt_string, '%Y%m%d')
                    return timezone.make_aware(dt)
                    
        except Exception as e:
            logger.warning(f"Error parsing datetime '{dt_string}' with timezone '{tzid}': {e}")
            
        return None
    
    def _parse_priority(self, priority_string):
        """
        Parse ICS priority to our reminder priority system
        
        Args:
            priority_string: ICS priority (0-9)
            
        Returns:
            Our priority integer (0=None, 1=High, 2=Medium, 3=Low)
        """
        try:
            ics_priority = int(priority_string)
            
            # ICS priority: 1-4 = High, 5 = Medium, 6-9 = Low, 0 = Undefined
            if 1 <= ics_priority <= 4:
                return 1  # High
            elif ics_priority == 5:
                return 2  # Medium
            elif 6 <= ics_priority <= 9:
                return 3  # Low
            else:
                return 0  # None
                
        except (ValueError, TypeError):
            return 0  # None
    
    def get_reminder_data(self):
        """
        Convert parsed events to reminder data format
        
        Returns:
            List of dictionaries suitable for creating Reminder objects
        """
        reminder_data = []
        
        for event in self.events:
            # Skip events without title
            if not event.get('title'):
                continue
            
            # Determine due date and time
            due_datetime = event.get('due_datetime') or event.get('start_datetime')
            if not due_datetime:
                continue
            
            due_date = due_datetime.date()
            due_time = due_datetime.time()
            
            # Create reminder data
            reminder = {
                'title': event.get('title', 'Imported Event')[:50],  # Limit to 50 chars
                'notes': '',  # Keep notes field shorter for backward compatibility
                'due_date': due_date,
                'due_time': due_time,
                'priority': event.get('priority', 0),
                'completed': event.get('status') == 'COMPLETED',
                'description': event.get('description', ''),  # Full description in new field
                'location_url': event.get('url', ''),  # URL from calendar event
            }
            
            # Add location to notes for quick reference, but keep full description separate
            if event.get('location'):
                location = event['location'][:45]  # Leave room for "Location: "
                reminder['notes'] = f"Location: {location}"[:50]
            
            reminder_data.append(reminder)
        
        return reminder_data
