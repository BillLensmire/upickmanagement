import requests
import logging
from decimal import Decimal
from datetime import date, timedelta
from django.conf import settings

logger = logging.getLogger(__name__)

FORECAST_BASE_URL = getattr(
    settings, 'WEATHER_OPENMETEO_BASE_URL', 'https://api.open-meteo.com/v1'
)
ARCHIVE_BASE_URL = getattr(
    settings, 'WEATHER_OPENMETEO_ARCHIVE_URL', 'https://archive-api.open-meteo.com/v1'
)

REQUEST_TIMEOUT = 15


def _c_to_f(celsius):
    """Convert Celsius to Fahrenheit."""
    if celsius is None:
        return None
    return round(Decimal(str(celsius)) * Decimal('1.8') + Decimal('32'), 2)


def _mm_to_in(mm):
    """Convert millimeters to inches."""
    if mm is None:
        return None
    return round(Decimal(str(mm)) / Decimal('25.4'), 2)


def _kmh_to_mph(kmh):
    """Convert km/h to mph."""
    if kmh is None:
        return None
    return round(Decimal(str(kmh)) * Decimal('0.621371'), 2)


def get_historical_daily(lat, lon, start_date, end_date):
    """
    Fetch historical daily weather data from Open-Meteo archive API.
    Returns list of dicts with date, high, low, avg temps, precip, wind, humidity.
    """
    url = f"{ARCHIVE_BASE_URL}/archive"
    params = {
        'latitude': float(lat),
        'longitude': float(lon),
        'start_date': start_date.isoformat(),
        'end_date': end_date.isoformat(),
        'daily': ','.join([
            'temperature_2m_max',
            'temperature_2m_min',
            'temperature_2m_mean',
            'precipitation_sum',
            'windspeed_10m_max',
            'windgusts_10m_max',
            'relative_humidity_2m_mean',
        ]),
        'temperature_unit': 'fahrenheit',
        'windspeed_unit': 'mph',
        'precipitation_unit': 'inch',
        'timezone': 'America/Chicago',
    }
    try:
        resp = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        daily = data.get('daily', {})
        dates = daily.get('time', [])
        results = []
        for i, d in enumerate(dates):
            results.append({
                'date': d,
                'high_temp_f': daily.get('temperature_2m_max', [None])[i],
                'low_temp_f': daily.get('temperature_2m_min', [None])[i],
                'avg_temp_f': daily.get('temperature_2m_mean', [None])[i],
                'precipitation_in': daily.get('precipitation_sum', [None])[i],
                'avg_wind_speed_mph': daily.get('windspeed_10m_max', [None])[i],
                'max_wind_gust_mph': daily.get('windgusts_10m_max', [None])[i],
                'avg_humidity_pct': daily.get('relative_humidity_2m_mean', [None])[i],
            })
        return results
    except requests.RequestException as e:
        logger.error(f"Open-Meteo archive API error: {e}")
        return []


def get_extended_forecast(lat, lon, days=16):
    """
    Fetch extended daily forecast from Open-Meteo (up to 16 days).
    Returns list of daily forecast dicts.
    """
    url = f"{FORECAST_BASE_URL}/forecast"
    params = {
        'latitude': float(lat),
        'longitude': float(lon),
        'daily': ','.join([
            'temperature_2m_max',
            'temperature_2m_min',
            'temperature_2m_mean',
            'precipitation_sum',
            'precipitation_probability_max',
            'windspeed_10m_max',
            'windgusts_10m_max',
            'winddirection_10m_dominant',
            'relative_humidity_2m_mean',
        ]),
        'temperature_unit': 'fahrenheit',
        'windspeed_unit': 'mph',
        'precipitation_unit': 'inch',
        'timezone': 'America/Chicago',
        'forecast_days': min(days, 16),
    }
    try:
        resp = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        daily = data.get('daily', {})
        dates = daily.get('time', [])
        results = []
        for i, d in enumerate(dates):
            results.append({
                'date': d,
                'high_temp_f': daily.get('temperature_2m_max', [None])[i],
                'low_temp_f': daily.get('temperature_2m_min', [None])[i],
                'avg_temp_f': daily.get('temperature_2m_mean', [None])[i],
                'precipitation_in': daily.get('precipitation_sum', [None])[i],
                'precipitation_probability': daily.get('precipitation_probability_max', [None])[i],
                'avg_wind_speed_mph': daily.get('windspeed_10m_max', [None])[i],
                'max_wind_gust_mph': daily.get('windgusts_10m_max', [None])[i],
                'wind_direction_deg': daily.get('winddirection_10m_dominant', [None])[i],
                'avg_humidity_pct': daily.get('relative_humidity_2m_mean', [None])[i],
            })
        return results
    except requests.RequestException as e:
        logger.error(f"Open-Meteo forecast API error: {e}")
        return []


def get_hourly_forecast(lat, lon, hours=48):
    """
    Fetch hourly forecast from Open-Meteo (supplements NWS for pressure/dewpoint).
    Returns list of hourly dicts.
    """
    url = f"{FORECAST_BASE_URL}/forecast"
    params = {
        'latitude': float(lat),
        'longitude': float(lon),
        'hourly': ','.join([
            'temperature_2m',
            'relative_humidity_2m',
            'dewpoint_2m',
            'surface_pressure',
            'windspeed_10m',
            'windgusts_10m',
            'winddirection_10m',
            'precipitation_probability',
        ]),
        'temperature_unit': 'fahrenheit',
        'windspeed_unit': 'mph',
        'precipitation_unit': 'inch',
        'timezone': 'America/Chicago',
        'forecast_hours': hours,
    }
    try:
        resp = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        hourly = data.get('hourly', {})
        times = hourly.get('time', [])
        results = []
        for i, t in enumerate(times):
            pressure_hpa = hourly.get('surface_pressure', [None])[i]
            pressure_inhg = None
            if pressure_hpa is not None:
                pressure_inhg = round(Decimal(str(pressure_hpa)) * Decimal('0.02953'), 2)
            results.append({
                'forecast_time': t,
                'temperature_f': hourly.get('temperature_2m', [None])[i],
                'humidity_pct': hourly.get('relative_humidity_2m', [None])[i],
                'dewpoint_f': hourly.get('dewpoint_2m', [None])[i],
                'wind_speed_mph': hourly.get('windspeed_10m', [None])[i],
                'wind_gust_mph': hourly.get('windgusts_10m', [None])[i],
                'wind_direction_deg': hourly.get('winddirection_10m', [None])[i],
                'barometric_pressure_inhg': pressure_inhg,
                'precipitation_probability_pct': hourly.get('precipitation_probability', [None])[i],
            })
        return results
    except requests.RequestException as e:
        logger.error(f"Open-Meteo hourly forecast API error: {e}")
        return []


# WMO Weather Code to condition text and icon mapping
WMO_CODE_MAP = {
    0: ('Clear Sky', 'bi-sun-fill'),
    1: ('Mainly Clear', 'bi-sun-fill'),
    2: ('Partly Cloudy', 'bi-cloud-sun-fill'),
    3: ('Overcast', 'bi-clouds-fill'),
    45: ('Foggy', 'bi-cloud-fog-fill'),
    48: ('Depositing Rime Fog', 'bi-cloud-fog-fill'),
    51: ('Light Drizzle', 'bi-cloud-drizzle-fill'),
    53: ('Moderate Drizzle', 'bi-cloud-drizzle-fill'),
    55: ('Dense Drizzle', 'bi-cloud-drizzle-fill'),
    56: ('Light Freezing Drizzle', 'bi-cloud-sleet-fill'),
    57: ('Dense Freezing Drizzle', 'bi-cloud-sleet-fill'),
    61: ('Slight Rain', 'bi-cloud-rain-fill'),
    63: ('Moderate Rain', 'bi-cloud-rain-fill'),
    65: ('Heavy Rain', 'bi-cloud-rain-heavy-fill'),
    66: ('Light Freezing Rain', 'bi-cloud-sleet-fill'),
    67: ('Heavy Freezing Rain', 'bi-cloud-sleet-fill'),
    71: ('Slight Snow', 'bi-cloud-snow-fill'),
    73: ('Moderate Snow', 'bi-cloud-snow-fill'),
    75: ('Heavy Snow', 'bi-cloud-snow-fill'),
    77: ('Snow Grains', 'bi-cloud-snow-fill'),
    80: ('Slight Rain Showers', 'bi-cloud-rain-fill'),
    81: ('Moderate Rain Showers', 'bi-cloud-rain-fill'),
    82: ('Violent Rain Showers', 'bi-cloud-rain-heavy-fill'),
    85: ('Slight Snow Showers', 'bi-cloud-snow-fill'),
    86: ('Heavy Snow Showers', 'bi-cloud-snow-fill'),
    95: ('Thunderstorm', 'bi-cloud-lightning-rain-fill'),
    96: ('Thunderstorm w/ Slight Hail', 'bi-cloud-lightning-rain-fill'),
    99: ('Thunderstorm w/ Heavy Hail', 'bi-cloud-lightning-rain-fill'),
}


def get_visual_forecast(lat, lon, days=10):
    """
    Fetch hourly + daily data from Open-Meteo for the visual forecast page.
    Returns dict with 'hourly' and 'daily' keys for chart rendering.
    """
    url = f"{FORECAST_BASE_URL}/forecast"
    params = {
        'latitude': float(lat),
        'longitude': float(lon),
        'hourly': ','.join([
            'temperature_2m',
            'cloud_cover',
            'precipitation_probability',
            'snowfall',
            'windspeed_10m',
            'winddirection_10m',
        ]),
        'daily': ','.join([
            'temperature_2m_max',
            'temperature_2m_min',
            'precipitation_sum',
            'snowfall_sum',
            'weathercode',
        ]),
        'temperature_unit': 'fahrenheit',
        'windspeed_unit': 'mph',
        'precipitation_unit': 'inch',
        'timezone': 'America/Chicago',
        'forecast_days': min(days, 16),
    }
    try:
        resp = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()

        # Parse hourly data
        hourly_raw = data.get('hourly', {})
        hourly_times = hourly_raw.get('time', [])
        hourly = {
            'times': hourly_times,
            'temperature_f': hourly_raw.get('temperature_2m', []),
            'cloud_cover_pct': hourly_raw.get('cloud_cover', []),
            'precip_probability_pct': hourly_raw.get('precipitation_probability', []),
            'snowfall_in': [],
            'wind_speed_mph': hourly_raw.get('windspeed_10m', []),
            'wind_direction_deg': hourly_raw.get('winddirection_10m', []),
        }
        # Convert snowfall from cm to inches
        for val in hourly_raw.get('snowfall', []):
            if val is not None:
                hourly['snowfall_in'].append(round(float(val) / 2.54, 2))
            else:
                hourly['snowfall_in'].append(0)

        # Derive snow probability: if snowfall > 0 in any hour, mark it
        # Use a simple heuristic: snow chance = precip chance when snowfall > 0
        snow_probability = []
        for i in range(len(hourly_times)):
            precip_prob = (hourly['precip_probability_pct'][i] or 0)
            snow_val = hourly['snowfall_in'][i] if i < len(hourly['snowfall_in']) else 0
            if snow_val > 0:
                snow_probability.append(precip_prob)
            else:
                snow_probability.append(0)
        hourly['snow_probability_pct'] = snow_probability

        # Parse daily data
        daily_raw = data.get('daily', {})
        daily_dates = daily_raw.get('time', [])
        daily = []
        for i, d in enumerate(daily_dates):
            wmo_code = daily_raw.get('weathercode', [None])[i]
            condition_text, icon_class = WMO_CODE_MAP.get(
                wmo_code, ('Unknown', 'bi-question-circle')
            )
            precip = daily_raw.get('precipitation_sum', [0])[i] or 0
            snowfall = daily_raw.get('snowfall_sum', [0])[i] or 0
            daily.append({
                'date': d,
                'high_temp_f': daily_raw.get('temperature_2m_max', [None])[i],
                'low_temp_f': daily_raw.get('temperature_2m_min', [None])[i],
                'precipitation_in': round(float(precip), 2),
                'snowfall_in': round(float(snowfall) / 2.54, 2) if snowfall else 0,
                'weathercode': wmo_code,
                'condition_text': condition_text,
                'icon_class': icon_class,
            })

        return {'hourly': hourly, 'daily': daily}
    except requests.RequestException as e:
        logger.error(f"Open-Meteo visual forecast API error: {e}")
        return {'hourly': {}, 'daily': []}
