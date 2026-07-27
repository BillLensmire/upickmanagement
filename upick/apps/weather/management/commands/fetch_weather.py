from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth.models import Group
from apps.planning.models import GardenConfiguration
from apps.weather.models import (
    WeatherObservation, HourlyForecast, ForecastPeriod, WeatherAlert,
)
from apps.weather.services import nws_service, openmeteo_service
from datetime import datetime
from decimal import Decimal
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Fetch current weather observations, forecasts, and alerts from NWS and Open-Meteo'

    def add_arguments(self, parser):
        parser.add_argument(
            '--group', type=str, default=None,
            help='Only fetch for a specific group name',
        )
        parser.add_argument(
            '--dry-run', action='store_true',
            help='Show what would be fetched without saving',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        group_name = options.get('group')

        configs = GardenConfiguration.objects.filter(
            latitude__isnull=False,
            longitude__isnull=False,
            nws_grid_office__gt='',
        ).select_related('group')

        if group_name:
            configs = configs.filter(group__name=group_name)

        if not configs.exists():
            self.stdout.write(self.style.WARNING(
                'No configured locations found. Use the Weather Config page to set up a location.'
            ))
            return

        for config in configs:
            group = config.group
            self.stdout.write(f"\nProcessing group: {group.name}")
            self.stdout.write(f"  Location: {config.latitude}, {config.longitude}")
            self.stdout.write(f"  NWS Office: {config.nws_grid_office} ({config.nws_grid_x},{config.nws_grid_y})")

            # 1. Current observation
            if config.nws_station_id:
                self._fetch_observation(config, group, dry_run)

            # 2. Hourly forecast (NWS + Open-Meteo merge)
            self._fetch_hourly(config, group, dry_run)

            # 3. 7-day forecast (NWS)
            self._fetch_forecast(config, group, dry_run)

            # 4. Extended forecast (Open-Meteo 16-day)
            self._fetch_extended(config, group, dry_run)

            # 5. Active alerts
            self._fetch_alerts(config, group, dry_run)

        self.stdout.write(self.style.SUCCESS('\nWeather fetch complete.'))

    def _fetch_observation(self, config, group, dry_run):
        self.stdout.write(f"  Fetching observation from {config.nws_station_id}...")
        obs_data = nws_service.get_current_observation(config.nws_station_id)
        if not obs_data:
            self.stdout.write(self.style.WARNING('    Failed to fetch observation'))
            return

        if dry_run:
            self.stdout.write(f"    [DRY RUN] Temp: {obs_data.get('temperature_f')}°F, "
                            f"Conditions: {obs_data.get('conditions_text')}")
            return

        timestamp = obs_data.get('timestamp')
        if timestamp:
            # Check for duplicate
            exists = WeatherObservation.objects.filter(
                group=group, source='nws', timestamp=timestamp
            ).exists()
            if exists:
                self.stdout.write('    Observation already exists, skipping')
                return

        try:
            WeatherObservation.objects.create(
                group=group,
                source='nws',
                timestamp=timestamp or timezone.now(),
                temperature_f=obs_data.get('temperature_f'),
                humidity_pct=obs_data.get('humidity_pct'),
                dewpoint_f=obs_data.get('dewpoint_f'),
                wind_speed_mph=obs_data.get('wind_speed_mph'),
                wind_gust_mph=obs_data.get('wind_gust_mph'),
                wind_direction_deg=obs_data.get('wind_direction_deg'),
                wind_direction_cardinal=obs_data.get('wind_direction_cardinal', ''),
                barometric_pressure_inhg=obs_data.get('barometric_pressure_inhg'),
                heat_index_f=obs_data.get('heat_index_f'),
                wind_chill_f=obs_data.get('wind_chill_f'),
                conditions_text=obs_data.get('conditions_text', ''),
                conditions_icon=obs_data.get('conditions_icon', ''),
                raw_json=obs_data.get('raw_json'),
            )
            self.stdout.write(self.style.SUCCESS(
                f"    Saved: {obs_data.get('temperature_f')}°F, {obs_data.get('conditions_text')}"
            ))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"    Error saving observation: {e}"))

    def _fetch_hourly(self, config, group, dry_run):
        self.stdout.write('  Fetching hourly forecast...')

        # NWS hourly
        nws_hourly = nws_service.get_hourly_forecast(
            config.nws_grid_office, config.nws_grid_x, config.nws_grid_y
        )

        # Open-Meteo hourly (for pressure, dewpoint supplement)
        om_hourly = openmeteo_service.get_hourly_forecast(
            float(config.latitude), float(config.longitude), hours=48
        )

        # Build Open-Meteo lookup by hour
        om_lookup = {}
        for h in om_hourly:
            ft = h.get('forecast_time', '')
            if ft:
                # Open-Meteo returns ISO format without timezone
                hour_key = ft[:13]  # YYYY-MM-DDTHH
                om_lookup[hour_key] = h

        if dry_run:
            self.stdout.write(f"    [DRY RUN] NWS: {len(nws_hourly)} hours, Open-Meteo: {len(om_hourly)} hours")
            return

        saved = 0
        for h in nws_hourly[:48]:  # Limit to 48 hours
            ft = h.get('forecast_time')
            if not ft:
                continue

            # Try to merge Open-Meteo data for pressure/dewpoint
            hour_key = ft[:13] if isinstance(ft, str) else ''
            om = om_lookup.get(hour_key, {})

            dewpoint = h.get('dewpoint_f')
            if dewpoint is None and om.get('dewpoint_f') is not None:
                dewpoint = om['dewpoint_f']

            pressure = h.get('barometric_pressure_inhg')
            if pressure is None and om.get('barometric_pressure_inhg') is not None:
                pressure = om['barometric_pressure_inhg']

            wind_gust = h.get('wind_gust_mph')
            if wind_gust is None and om.get('wind_gust_mph') is not None:
                wind_gust = om['wind_gust_mph']

            try:
                HourlyForecast.objects.update_or_create(
                    group=group,
                    forecast_time=ft,
                    defaults={
                        'temperature_f': h.get('temperature_f'),
                        'humidity_pct': h.get('humidity_pct'),
                        'dewpoint_f': dewpoint,
                        'wind_speed_mph': h.get('wind_speed_mph'),
                        'wind_gust_mph': wind_gust,
                        'wind_direction_cardinal': h.get('wind_direction_cardinal', ''),
                        'barometric_pressure_inhg': pressure,
                        'precipitation_probability_pct': h.get('precipitation_probability_pct'),
                        'conditions_text': h.get('conditions_text', ''),
                        'conditions_icon': h.get('conditions_icon', ''),
                    }
                )
                saved += 1
            except Exception as e:
                logger.warning(f"Error saving hourly forecast: {e}")

        self.stdout.write(self.style.SUCCESS(f"    Saved {saved} hourly forecast records"))

        # Clean up old hourly data (older than 6 hours ago)
        cutoff = timezone.now() - timezone.timedelta(hours=6)
        deleted = HourlyForecast.objects.filter(
            group=group, forecast_time__lt=cutoff
        ).delete()[0]
        if deleted:
            self.stdout.write(f"    Cleaned up {deleted} old hourly records")

    def _fetch_forecast(self, config, group, dry_run):
        self.stdout.write('  Fetching 7-day NWS forecast...')
        periods = nws_service.get_forecast(
            config.nws_grid_office, config.nws_grid_x, config.nws_grid_y
        )

        if dry_run:
            self.stdout.write(f"    [DRY RUN] {len(periods)} forecast periods")
            return

        if not periods:
            self.stdout.write(self.style.WARNING('    No forecast periods returned'))
            return

        # Clear old NWS forecast periods for this group
        ForecastPeriod.objects.filter(group=group, source='nws').delete()

        saved = 0
        for p in periods:
            try:
                ForecastPeriod.objects.create(
                    group=group,
                    source='nws',
                    period_name=p['period_name'],
                    period_number=p['period_number'],
                    start_time=p['start_time'],
                    end_time=p['end_time'],
                    temperature=p['temperature'],
                    temperature_unit=p.get('temperature_unit', 'F'),
                    is_daytime=p.get('is_daytime', True),
                    wind_speed=p.get('wind_speed', ''),
                    wind_direction=p.get('wind_direction', ''),
                    short_forecast=p.get('short_forecast', ''),
                    detailed_forecast=p.get('detailed_forecast', ''),
                    icon_url=p.get('icon_url', ''),
                    precipitation_probability=p.get('precipitation_probability'),
                )
                saved += 1
            except Exception as e:
                logger.warning(f"Error saving forecast period: {e}")

        self.stdout.write(self.style.SUCCESS(f"    Saved {saved} NWS forecast periods"))

    def _fetch_extended(self, config, group, dry_run):
        self.stdout.write('  Fetching 16-day Open-Meteo forecast...')
        extended = openmeteo_service.get_extended_forecast(
            float(config.latitude), float(config.longitude), days=16
        )

        if dry_run:
            self.stdout.write(f"    [DRY RUN] {len(extended)} extended forecast days")
            return

        if not extended:
            self.stdout.write(self.style.WARNING('    No extended forecast data returned'))
            return

        # Clear old Open-Meteo forecast periods
        ForecastPeriod.objects.filter(group=group, source='open_meteo').delete()

        saved = 0
        for i, day in enumerate(extended):
            try:
                date_str = day.get('date', '')
                high = day.get('high_temp_f')
                low = day.get('low_temp_f')

                # Parse date to create start/end times
                from datetime import datetime as dt
                d = dt.strptime(date_str, '%Y-%m-%d')
                start = timezone.make_aware(d.replace(hour=6))
                end = timezone.make_aware(d.replace(hour=18))

                wind_speed = ''
                if day.get('avg_wind_speed_mph') is not None:
                    wind_speed = f"{day['avg_wind_speed_mph']:.0f} mph"
                    if day.get('max_wind_gust_mph'):
                        wind_speed += f" (gusts {day['max_wind_gust_mph']:.0f})"

                short = ''
                if day.get('precipitation_probability') and day['precipitation_probability'] > 30:
                    short = f"Precip likely ({day['precipitation_probability']}%)"
                elif high and high > 90:
                    short = "Hot"
                elif low and low < 35:
                    short = "Cold / Frost risk"

                ForecastPeriod.objects.create(
                    group=group,
                    source='open_meteo',
                    period_name=d.strftime('%A'),
                    period_number=i + 1,
                    start_time=start,
                    end_time=end,
                    temperature=int(high) if high else 0,
                    temperature_unit='F',
                    is_daytime=True,
                    wind_speed=wind_speed,
                    wind_direction='',
                    short_forecast=short,
                    detailed_forecast=(
                        f"High: {high:.0f}°F, Low: {low:.0f}°F. "
                        f"Humidity: {day.get('avg_humidity_pct', '—')}%. "
                        f"Precip: {day.get('precipitation_in', 0):.2f}\"."
                    ) if high and low else '',
                    precipitation_probability=day.get('precipitation_probability'),
                )
                saved += 1
            except Exception as e:
                logger.warning(f"Error saving extended forecast: {e}")

        self.stdout.write(self.style.SUCCESS(f"    Saved {saved} Open-Meteo forecast periods"))

    def _fetch_alerts(self, config, group, dry_run):
        self.stdout.write('  Fetching active alerts...')
        alerts = nws_service.get_active_alerts(
            float(config.latitude), float(config.longitude)
        )

        if dry_run:
            self.stdout.write(f"    [DRY RUN] {len(alerts)} active alerts")
            for a in alerts:
                self.stdout.write(f"      {a.get('event_type')}: {a.get('headline', '')[:80]}")
            return

        # Mark existing alerts as inactive if they've expired
        WeatherAlert.objects.filter(
            group=group, is_active=True, expires__lt=timezone.now()
        ).update(is_active=False)

        saved = 0
        for a in alerts:
            alert_id = a.get('alert_id', '')
            if not alert_id:
                continue

            try:
                _, created = WeatherAlert.objects.update_or_create(
                    group=group,
                    alert_id=alert_id,
                    defaults={
                        'event_type': a.get('event_type', ''),
                        'severity': a.get('severity', 'unknown'),
                        'urgency': a.get('urgency', ''),
                        'headline': a.get('headline', '')[:500],
                        'description': a.get('description', ''),
                        'instruction': a.get('instruction', ''),
                        'onset': a.get('onset'),
                        'expires': a.get('expires'),
                        'is_active': True,
                    }
                )
                if created:
                    saved += 1
            except Exception as e:
                logger.warning(f"Error saving alert: {e}")

        active_count = WeatherAlert.objects.filter(group=group, is_active=True).count()
        self.stdout.write(self.style.SUCCESS(
            f"    {saved} new alerts, {active_count} total active"
        ))
