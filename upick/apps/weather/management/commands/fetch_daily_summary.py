from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth.models import Group
from apps.planning.models import GardenConfiguration
from apps.weather.models import WeatherObservation, DailyWeatherSummary, GDUTracker
from apps.weather.services import openmeteo_service, gdu_service
from datetime import date, timedelta, datetime
from decimal import Decimal
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Build daily weather summaries, backfill historical data, and recalculate GDU trackers'

    def add_arguments(self, parser):
        parser.add_argument(
            '--group', type=str, default=None,
            help='Only process a specific group name',
        )
        parser.add_argument(
            '--backfill-year', type=int, default=None,
            help='Backfill historical data for a specific year from Open-Meteo',
        )
        parser.add_argument(
            '--backfill-days', type=int, default=None,
            help='Backfill the last N days from Open-Meteo',
        )
        parser.add_argument(
            '--dry-run', action='store_true',
            help='Show what would be done without saving',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        group_name = options.get('group')
        backfill_year = options.get('backfill_year')
        backfill_days = options.get('backfill_days')

        configs = GardenConfiguration.objects.filter(
            latitude__isnull=False,
            longitude__isnull=False,
        ).select_related('group')

        if group_name:
            configs = configs.filter(group__name=group_name)

        if not configs.exists():
            self.stdout.write(self.style.WARNING('No configured locations found.'))
            return

        for config in configs:
            group = config.group
            self.stdout.write(f"\nProcessing group: {group.name}")

            if backfill_year:
                self._backfill_year(config, group, backfill_year, dry_run)
            elif backfill_days:
                start = date.today() - timedelta(days=backfill_days)
                end = date.today() - timedelta(days=1)
                self._backfill_range(config, group, start, end, dry_run)
            else:
                # Normal nightly run: summarize today from observations
                self._summarize_today(config, group, dry_run)

            # Recalculate all active GDU trackers
            self._recalculate_gdu(group, dry_run)

        self.stdout.write(self.style.SUCCESS('\nDaily summary complete.'))

    def _summarize_today(self, config, group, dry_run):
        """Build today's summary from WeatherObservation records."""
        today = timezone.localdate()
        self.stdout.write(f"  Summarizing {today}...")

        observations = WeatherObservation.objects.filter(
            group=group,
            timestamp__date=today,
        )

        if not observations.exists():
            self.stdout.write('    No observations for today, fetching from Open-Meteo...')
            # Fallback: fetch yesterday and today from Open-Meteo
            yesterday = today - timedelta(days=1)
            self._backfill_range(config, group, yesterday, today, dry_run)
            return

        temps = [o.temperature_f for o in observations if o.temperature_f is not None]
        humids = [o.humidity_pct for o in observations if o.humidity_pct is not None]
        winds = [o.wind_speed_mph for o in observations if o.wind_speed_mph is not None]
        gusts = [o.wind_gust_mph for o in observations if o.wind_gust_mph is not None]

        if not temps:
            self.stdout.write('    No temperature data in observations')
            return

        high = max(temps)
        low = min(temps)
        avg = sum(temps) / len(temps)
        avg_humid = sum(humids) / len(humids) if humids else None
        avg_wind = sum(winds) / len(winds) if winds else None
        max_gust = max(gusts) if gusts else None

        gdu_50 = gdu_service.calculate_daily_gdu(high, low, Decimal('50'))
        gdu_40 = gdu_service.calculate_daily_gdu(high, low, Decimal('40'))

        if dry_run:
            self.stdout.write(f"    [DRY RUN] H:{high} L:{low} Avg:{avg:.1f} GDU50:{gdu_50} GDU40:{gdu_40}")
            return

        DailyWeatherSummary.objects.update_or_create(
            group=group,
            date=today,
            defaults={
                'high_temp_f': high,
                'low_temp_f': low,
                'avg_temp_f': round(avg, 2),
                'avg_humidity_pct': round(avg_humid, 2) if avg_humid else None,
                'avg_wind_speed_mph': round(avg_wind, 2) if avg_wind else None,
                'max_wind_gust_mph': max_gust,
                'gdu_base50': gdu_50,
                'gdu_base40': gdu_40,
                'source': 'calculated',
            }
        )
        self.stdout.write(self.style.SUCCESS(
            f"    Saved: H:{high}°F L:{low}°F GDU50:{gdu_50} GDU40:{gdu_40}"
        ))

    def _backfill_year(self, config, group, year, dry_run):
        """Backfill an entire year from Open-Meteo archive."""
        start = date(year, 1, 1)
        end = min(date(year, 12, 31), date.today() - timedelta(days=1))
        if start > end:
            self.stdout.write(f"  Year {year} is in the future, skipping")
            return
        self.stdout.write(f"  Backfilling {year}: {start} to {end}")
        self._backfill_range(config, group, start, end, dry_run)

    def _backfill_range(self, config, group, start_date, end_date, dry_run):
        """Backfill a date range from Open-Meteo archive API."""
        self.stdout.write(f"  Fetching Open-Meteo data: {start_date} to {end_date}...")

        # Open-Meteo limits requests; chunk into 90-day blocks
        current_start = start_date
        total_saved = 0
        total_skipped = 0

        while current_start <= end_date:
            chunk_end = min(current_start + timedelta(days=89), end_date)
            data = openmeteo_service.get_historical_daily(
                float(config.latitude), float(config.longitude),
                current_start, chunk_end
            )

            if not data:
                self.stdout.write(self.style.WARNING(
                    f"    No data returned for {current_start} to {chunk_end}"
                ))
                current_start = chunk_end + timedelta(days=1)
                continue

            for day in data:
                d = day.get('date')
                if not d:
                    continue
                try:
                    day_date = datetime.strptime(d, '%Y-%m-%d').date()
                except ValueError:
                    continue

                high = day.get('high_temp_f')
                low = day.get('low_temp_f')

                if high is None or low is None:
                    continue

                high_d = Decimal(str(high))
                low_d = Decimal(str(low))
                gdu_50 = gdu_service.calculate_daily_gdu(high_d, low_d, Decimal('50'))
                gdu_40 = gdu_service.calculate_daily_gdu(high_d, low_d, Decimal('40'))

                if dry_run:
                    total_saved += 1
                    continue

                _, created = DailyWeatherSummary.objects.update_or_create(
                    group=group,
                    date=day_date,
                    defaults={
                        'high_temp_f': high_d,
                        'low_temp_f': low_d,
                        'avg_temp_f': Decimal(str(day.get('avg_temp_f', 0))) if day.get('avg_temp_f') else (high_d + low_d) / 2,
                        'precipitation_in': Decimal(str(day.get('precipitation_in', 0))) if day.get('precipitation_in') is not None else None,
                        'avg_humidity_pct': Decimal(str(day.get('avg_humidity_pct', 0))) if day.get('avg_humidity_pct') is not None else None,
                        'avg_wind_speed_mph': Decimal(str(day.get('avg_wind_speed_mph', 0))) if day.get('avg_wind_speed_mph') is not None else None,
                        'max_wind_gust_mph': Decimal(str(day.get('max_wind_gust_mph', 0))) if day.get('max_wind_gust_mph') is not None else None,
                        'gdu_base50': gdu_50,
                        'gdu_base40': gdu_40,
                        'source': 'open_meteo',
                    }
                )
                if created:
                    total_saved += 1
                else:
                    total_skipped += 1

            current_start = chunk_end + timedelta(days=1)

        if dry_run:
            self.stdout.write(f"    [DRY RUN] Would save {total_saved} daily summaries")
        else:
            self.stdout.write(self.style.SUCCESS(
                f"    Saved {total_saved} new, updated {total_skipped} existing daily summaries"
            ))

    def _recalculate_gdu(self, group, dry_run):
        """Recalculate all active GDU trackers for this group."""
        trackers = GDUTracker.objects.filter(group=group, is_active=True)
        if not trackers.exists():
            return

        self.stdout.write(f"  Recalculating {trackers.count()} GDU tracker(s)...")
        for tracker in trackers:
            if dry_run:
                self.stdout.write(f"    [DRY RUN] {tracker.name}: current {tracker.accumulated_gdu} GDU")
                continue

            new_gdu = gdu_service.recalculate_tracker(tracker)
            self.stdout.write(f"    {tracker.name}: {new_gdu:.1f} GDU (base {tracker.base_temp_f}°F)")
