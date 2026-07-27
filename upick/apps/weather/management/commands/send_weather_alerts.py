from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group
from apps.planning.models import GardenConfiguration
from apps.weather.services import alert_service
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Evaluate weather conditions and send crop/weather alert emails'

    def add_arguments(self, parser):
        parser.add_argument(
            '--group', type=str, default=None,
            help='Only process a specific group name',
        )
        parser.add_argument(
            '--dry-run', action='store_true',
            help='Evaluate alerts without sending emails',
        )
        parser.add_argument(
            '--skip-email', action='store_true',
            help='Create alerts but skip email sending',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        skip_email = options['skip_email']
        group_name = options.get('group')

        configs = GardenConfiguration.objects.filter(
            latitude__isnull=False,
            longitude__isnull=False,
            weather_alerts_enabled=True,
        ).select_related('group')

        if group_name:
            configs = configs.filter(group__name=group_name)

        if not configs.exists():
            self.stdout.write(self.style.WARNING(
                'No groups with weather alerts enabled.'
            ))
            return

        for config in configs:
            group = config.group
            self.stdout.write(f"\nEvaluating alerts for: {group.name}")

            all_alerts = []

            # Frost alerts
            self.stdout.write('  Checking frost risk...')
            frost_alerts = alert_service.evaluate_frost_alerts(group)
            if frost_alerts:
                for a in frost_alerts:
                    self.stdout.write(self.style.WARNING(f"    FROST: {a.title}"))
                all_alerts.extend(frost_alerts)
            else:
                self.stdout.write('    No frost risk')

            # Storm alerts
            self.stdout.write('  Checking storm alerts...')
            storm_alerts = alert_service.evaluate_storm_alerts(group)
            if storm_alerts:
                for a in storm_alerts:
                    self.stdout.write(self.style.WARNING(f"    STORM: {a.title}"))
                all_alerts.extend(storm_alerts)
            else:
                self.stdout.write('    No storm alerts')

            # Pest/disease/heat pressure
            self.stdout.write('  Checking pest/disease/heat pressure...')
            pest_alerts = alert_service.evaluate_pest_pressure(group)
            if pest_alerts:
                for a in pest_alerts:
                    self.stdout.write(self.style.WARNING(
                        f"    {a.get_alert_type_display()}: {a.title}"
                    ))
                all_alerts.extend(pest_alerts)
            else:
                self.stdout.write('    No pest/disease/heat alerts')

            # Send emails
            if all_alerts and not dry_run and not skip_email:
                self.stdout.write('  Sending alert emails...')
                sent = alert_service.send_alert_emails(group)
                if sent:
                    self.stdout.write(self.style.SUCCESS(
                        f"    Sent {sent} alert email(s)"
                    ))
                else:
                    self.stdout.write('    No emails sent')
            elif all_alerts and (dry_run or skip_email):
                self.stdout.write(f"    {len(all_alerts)} alert(s) created, email skipped")

            if not all_alerts:
                self.stdout.write(self.style.SUCCESS('  All clear — no new alerts'))

        self.stdout.write(self.style.SUCCESS('\nAlert evaluation complete.'))
