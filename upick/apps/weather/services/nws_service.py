import requests
import logging
from decimal import Decimal
from django.conf import settings

logger = logging.getLogger(__name__)

NWS_BASE_URL = getattr(settings, 'WEATHER_NWS_BASE_URL', 'https://api.weather.gov')
USER_AGENT = getattr(
    settings, 'WEATHER_USER_AGENT',
    f'(upick-farm-mgmt, {getattr(settings, "DEFAULT_FROM_EMAIL", "admin@example.com")})'
)

HEADERS = {
    'User-Agent': USER_AGENT,
    'Accept': 'application/geo+json',
}

REQUEST_TIMEOUT = 15


def _c_to_f(celsius):
    """Convert Celsius to Fahrenheit."""
    if celsius is None:
        return None
    return round(Decimal(str(celsius)) * Decimal('1.8') + Decimal('32'), 2)


def _pa_to_inhg(pascals):
    """Convert Pascals to inches of mercury."""
    if pascals is None:
        return None
    return round(Decimal(str(pascals)) / Decimal('3386.39'), 2)


def _mps_to_mph(mps):
    """Convert meters per second to miles per hour."""
    if mps is None:
        return None
    return round(Decimal(str(mps)) * Decimal('2.23694'), 2)


def _kmh_to_mph(kmh):
    """Convert km/h to mph."""
    if kmh is None:
        return None
    return round(Decimal(str(kmh)) * Decimal('0.621371'), 2)


def _degrees_to_cardinal(degrees):
    """Convert degrees to cardinal direction."""
    if degrees is None:
        return ''
    dirs = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE',
            'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW']
    idx = round(degrees / 22.5) % 16
    return dirs[idx]


def get_point_metadata(lat, lon):
    """
    Fetch NWS point metadata for a lat/lon.
    Returns dict with grid office, x, y, station, radar, zone info.
    """
    url = f"{NWS_BASE_URL}/points/{lat},{lon}"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        props = data.get('properties', {})

        # Get nearest observation station
        station_id = ''
        stations_url = props.get('observationStations', '')
        if stations_url:
            try:
                st_resp = requests.get(stations_url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
                st_resp.raise_for_status()
                st_data = st_resp.json()
                features = st_data.get('features', [])
                if features:
                    station_id = features[0].get('properties', {}).get('stationIdentifier', '')
            except Exception as e:
                logger.warning(f"Failed to fetch observation stations: {e}")

        return {
            'grid_office': props.get('gridId', ''),
            'grid_x': props.get('gridX'),
            'grid_y': props.get('gridY'),
            'station_id': station_id,
            'radar_station': props.get('radarStation', ''),
            'county_zone': props.get('county', '').split('/')[-1] if props.get('county') else '',
            'forecast_zone': props.get('forecastZone', '').split('/')[-1] if props.get('forecastZone') else '',
            'city': props.get('relativeLocation', {}).get('properties', {}).get('city', ''),
            'state': props.get('relativeLocation', {}).get('properties', {}).get('state', ''),
        }
    except requests.RequestException as e:
        logger.error(f"NWS points API error for {lat},{lon}: {e}")
        return None


def get_current_observation(station_id):
    """
    Fetch latest observation from a NWS station.
    Returns dict with parsed weather data.
    """
    url = f"{NWS_BASE_URL}/stations/{station_id}/observations/latest"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        props = data.get('properties', {})

        wind_dir = props.get('windDirection', {}).get('value')

        return {
            'timestamp': props.get('timestamp'),
            'temperature_f': _c_to_f(props.get('temperature', {}).get('value')),
            'humidity_pct': props.get('relativeHumidity', {}).get('value'),
            'dewpoint_f': _c_to_f(props.get('dewpoint', {}).get('value')),
            'wind_speed_mph': _mps_to_mph(props.get('windSpeed', {}).get('value')),
            'wind_gust_mph': _mps_to_mph(props.get('windGust', {}).get('value')),
            'wind_direction_deg': int(wind_dir) if wind_dir is not None else None,
            'wind_direction_cardinal': _degrees_to_cardinal(wind_dir),
            'barometric_pressure_inhg': _pa_to_inhg(
                props.get('barometricPressure', {}).get('value')
            ),
            'heat_index_f': _c_to_f(props.get('heatIndex', {}).get('value')),
            'wind_chill_f': _c_to_f(props.get('windChill', {}).get('value')),
            'precipitation_in': None,  # NWS obs doesn't always have precip
            'conditions_text': props.get('textDescription', ''),
            'conditions_icon': props.get('icon', ''),
            'raw_json': props,
        }
    except requests.RequestException as e:
        logger.error(f"NWS observation API error for station {station_id}: {e}")
        return None


def _parse_wind_speed_string(wind_str):
    """Parse NWS wind speed string like '10 mph' or '10 to 15 mph' into mph decimal."""
    if not wind_str:
        return None
    try:
        parts = wind_str.lower().replace('mph', '').strip().split('to')
        if len(parts) == 2:
            return Decimal(str(int(parts[1].strip())))
        return Decimal(str(int(parts[0].strip())))
    except (ValueError, IndexError):
        return None


def get_hourly_forecast(office, grid_x, grid_y):
    """
    Fetch hourly forecast from NWS.
    Returns list of hourly forecast dicts.
    """
    url = f"{NWS_BASE_URL}/gridpoints/{office}/{grid_x},{grid_y}/forecast/hourly"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        periods = data.get('properties', {}).get('periods', [])

        results = []
        for p in periods:
            wind_speed = _parse_wind_speed_string(p.get('windSpeed', ''))
            results.append({
                'forecast_time': p.get('startTime'),
                'temperature_f': p.get('temperature'),
                'humidity_pct': p.get('relativeHumidity', {}).get('value')
                    if isinstance(p.get('relativeHumidity'), dict)
                    else p.get('relativeHumidity'),
                'dewpoint_f': _c_to_f(
                    p.get('dewpoint', {}).get('value')
                ) if isinstance(p.get('dewpoint'), dict) else None,
                'wind_speed_mph': wind_speed,
                'wind_gust_mph': None,
                'wind_direction_cardinal': p.get('windDirection', ''),
                'barometric_pressure_inhg': None,
                'precipitation_probability_pct': p.get('probabilityOfPrecipitation', {}).get('value')
                    if isinstance(p.get('probabilityOfPrecipitation'), dict)
                    else None,
                'conditions_text': p.get('shortForecast', ''),
                'conditions_icon': p.get('icon', ''),
            })
        return results
    except requests.RequestException as e:
        logger.error(f"NWS hourly forecast API error for {office}/{grid_x},{grid_y}: {e}")
        return []


def get_forecast(office, grid_x, grid_y):
    """
    Fetch 7-day (14-period) forecast from NWS.
    Returns list of forecast period dicts.
    """
    url = f"{NWS_BASE_URL}/gridpoints/{office}/{grid_x},{grid_y}/forecast"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        periods = data.get('properties', {}).get('periods', [])

        results = []
        for p in periods:
            results.append({
                'period_name': p.get('name', ''),
                'period_number': p.get('number', 0),
                'start_time': p.get('startTime'),
                'end_time': p.get('endTime'),
                'temperature': p.get('temperature'),
                'temperature_unit': p.get('temperatureUnit', 'F'),
                'is_daytime': p.get('isDaytime', True),
                'wind_speed': p.get('windSpeed', ''),
                'wind_direction': p.get('windDirection', ''),
                'short_forecast': p.get('shortForecast', ''),
                'detailed_forecast': p.get('detailedForecast', ''),
                'icon_url': p.get('icon', ''),
                'precipitation_probability': p.get('probabilityOfPrecipitation', {}).get('value')
                    if isinstance(p.get('probabilityOfPrecipitation'), dict)
                    else None,
            })
        return results
    except requests.RequestException as e:
        logger.error(f"NWS forecast API error for {office}/{grid_x},{grid_y}: {e}")
        return []


def get_active_alerts(lat, lon):
    """
    Fetch active weather alerts for a lat/lon.
    Returns list of alert dicts.
    """
    url = f"{NWS_BASE_URL}/alerts/active?point={lat},{lon}"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        features = data.get('features', [])

        results = []
        for f in features:
            props = f.get('properties', {})
            severity_raw = (props.get('severity') or 'unknown').lower()
            if severity_raw not in ('minor', 'moderate', 'severe', 'extreme'):
                severity_raw = 'unknown'
            results.append({
                'alert_id': props.get('id', ''),
                'event_type': props.get('event', ''),
                'severity': severity_raw,
                'urgency': props.get('urgency', ''),
                'headline': props.get('headline', ''),
                'description': props.get('description', ''),
                'instruction': props.get('instruction') or '',
                'onset': props.get('onset'),
                'expires': props.get('expires'),
            })
        return results
    except requests.RequestException as e:
        logger.error(f"NWS alerts API error for {lat},{lon}: {e}")
        return []
