import logging
from decimal import Decimal
from datetime import timedelta
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string

logger = logging.getLogger(__name__)


def evaluate_frost_alerts(group):
    """
    Check hourly forecast for frost risk (temps ≤ 36°F).
    Creates CropAlert records for new frost warnings.
    """
    from apps.weather.models import HourlyForecast, CropAlert

    now = timezone.now()
    upcoming = HourlyForecast.objects.filter(
        group=group,
        forecast_time__gte=now,
        forecast_time__lte=now + timedelta(hours=48),
    ).order_by('forecast_time')

    frost_hours = []
    for h in upcoming:
        if h.temperature_f is not None and h.temperature_f <= Decimal('36'):
            frost_hours.append(h)

    if not frost_hours:
        return []

    # Check if we already have an active frost alert within the last 12 hours
    recent_frost = CropAlert.objects.filter(
        group=group,
        alert_type='frost',
        triggered_at__gte=now - timedelta(hours=12),
    ).exists()
    if recent_frost:
        return []

    min_temp = min(h.temperature_f for h in frost_hours)
    first_frost = frost_hours[0]
    last_frost = frost_hours[-1]

    if min_temp <= Decimal('32'):
        severity = 'critical'
        title = f"Hard Freeze Warning: {min_temp}°F forecast"
    elif min_temp <= Decimal('34'):
        severity = 'critical'
        title = f"Frost Warning: {min_temp}°F forecast"
    else:
        severity = 'warning'
        title = f"Frost Advisory: {min_temp}°F forecast"

    local_tz = timezone.get_current_timezone()
    first_time = first_frost.forecast_time.astimezone(local_tz).strftime('%a %I:%M %p')
    last_time = last_frost.forecast_time.astimezone(local_tz).strftime('%a %I:%M %p')

    alert = CropAlert.objects.create(
        group=group,
        alert_type='frost',
        severity=severity,
        title=title,
        message=(
            f"Temperatures as low as {min_temp}°F are forecast between "
            f"{first_time} and {last_time}. "
            f"{len(frost_hours)} hour(s) at or below 36°F."
        ),
        recommendation=(
            "Cover tender plants, bring potted plants inside. "
            "Consider row covers or frost blankets for field crops. "
            "Water soil before freeze to help insulate roots."
        ),
    )
    return [alert]


def evaluate_storm_alerts(group):
    """
    Check active NWS weather alerts for severe storms.
    Creates CropAlert records for storm-related NWS alerts.
    """
    from apps.weather.models import WeatherAlert, CropAlert

    storm_keywords = [
        'tornado', 'thunderstorm', 'severe', 'wind', 'hail',
        'flood', 'hurricane', 'tropical',
    ]

    active_nws = WeatherAlert.objects.filter(
        group=group,
        is_active=True,
    )

    new_alerts = []
    for nws_alert in active_nws:
        event_lower = nws_alert.event_type.lower()
        is_storm = any(kw in event_lower for kw in storm_keywords)
        if not is_storm:
            continue

        # Check for duplicate
        already_exists = CropAlert.objects.filter(
            group=group,
            alert_type='storm',
            title__contains=nws_alert.event_type,
            triggered_at__gte=timezone.now() - timedelta(hours=6),
        ).exists()
        if already_exists:
            continue

        severity_map = {
            'extreme': 'critical',
            'severe': 'critical',
            'moderate': 'warning',
            'minor': 'info',
        }
        crop_severity = severity_map.get(nws_alert.severity, 'warning')

        alert = CropAlert.objects.create(
            group=group,
            alert_type='storm',
            severity=crop_severity,
            title=f"{nws_alert.event_type}: {nws_alert.headline[:150]}",
            message=nws_alert.description[:2000],
            recommendation=nws_alert.instruction[:1000] if nws_alert.instruction else (
                "Secure loose items, protect greenhouse structures. "
                "Harvest mature crops if possible before storm arrival."
            ),
        )
        new_alerts.append(alert)

    return new_alerts


def evaluate_pest_pressure(group):
    """
    Evaluate weed, insect, and disease pressure based on weather and GDU.
    Creates CropAlert records when thresholds are met.
    """
    from apps.weather.models import DailyWeatherSummary, GDUTracker, CropAlert

    today = timezone.localdate()
    recent_days = DailyWeatherSummary.objects.filter(
        group=group,
        date__gte=today - timedelta(days=7),
        date__lte=today,
    ).order_by('-date')

    if not recent_days.exists():
        return []

    new_alerts = []

    # Compute 7-day averages
    temps = [s.avg_temp_f for s in recent_days if s.avg_temp_f is not None]
    humids = [s.avg_humidity_pct for s in recent_days if s.avg_humidity_pct is not None]
    precips = [s.precipitation_in for s in recent_days if s.precipitation_in is not None]

    avg_temp = sum(temps) / len(temps) if temps else Decimal('0')
    avg_humid = sum(humids) / len(humids) if humids else Decimal('0')
    total_precip = sum(precips) if precips else Decimal('0')

    # --- Weed pressure ---
    # Sustained warm temps + moisture = weed growth
    if avg_temp > Decimal('60') and total_precip > Decimal('0.5'):
        recent_weed = CropAlert.objects.filter(
            group=group, alert_type='weed_pressure',
            triggered_at__gte=timezone.now() - timedelta(days=5),
        ).exists()
        if not recent_weed:
            alert = CropAlert.objects.create(
                group=group,
                alert_type='weed_pressure',
                severity='info',
                title="Weed Pressure: Warm & wet conditions",
                message=(
                    f"7-day average temp {avg_temp:.0f}°F with {total_precip:.1f}\" "
                    f"precipitation. These conditions favor rapid weed germination and growth."
                ),
                recommendation=(
                    "Scout fields for weed emergence. Cultivate or apply pre-emergent "
                    "herbicides as appropriate. Mulch around crop rows."
                ),
            )
            new_alerts.append(alert)

    # --- Disease pressure ---
    # Prolonged high humidity (>80%) + moderate temps (60-85°F)
    if avg_humid > Decimal('80') and Decimal('60') < avg_temp < Decimal('85'):
        recent_disease = CropAlert.objects.filter(
            group=group, alert_type='disease_pressure',
            triggered_at__gte=timezone.now() - timedelta(days=5),
        ).exists()
        if not recent_disease:
            alert = CropAlert.objects.create(
                group=group,
                alert_type='disease_pressure',
                severity='warning',
                title="Disease Pressure: High humidity conditions",
                message=(
                    f"7-day average humidity {avg_humid:.0f}% with avg temp {avg_temp:.0f}°F. "
                    f"These conditions favor fungal diseases including blight, mildew, and rust."
                ),
                recommendation=(
                    "Scout for early disease symptoms. Improve air circulation around plants. "
                    "Consider preventive fungicide applications. Avoid overhead watering. "
                    "Remove infected plant material promptly."
                ),
            )
            new_alerts.append(alert)

    # --- Insect pressure based on GDU ---
    trackers = GDUTracker.objects.filter(group=group, is_active=True)
    for tracker in trackers:
        gdu = float(tracker.accumulated_gdu)
        if tracker.plant and tracker.plant.seed_type == 'CORN':
            # Corn rootworm emergence ~450-500 GDU base 50
            if 420 <= gdu <= 520:
                recent_insect = CropAlert.objects.filter(
                    group=group, alert_type='insect_pressure',
                    gdu_tracker=tracker,
                    triggered_at__gte=timezone.now() - timedelta(days=7),
                ).exists()
                if not recent_insect:
                    alert = CropAlert.objects.create(
                        group=group,
                        gdu_tracker=tracker,
                        alert_type='insect_pressure',
                        severity='warning',
                        title=f"Corn Rootworm Emergence Window ({tracker.name})",
                        message=(
                            f"Accumulated {gdu:.0f} GDU (base 50°F). Corn rootworm "
                            f"adults typically emerge at 450-500 GDU. Monitor for "
                            f"beetle activity."
                        ),
                        recommendation=(
                            "Scout for corn rootworm beetles. Check root systems for "
                            "feeding damage. Consider traps to monitor population levels."
                        ),
                    )
                    new_alerts.append(alert)

            # European corn borer first generation ~800-900 GDU
            if 780 <= gdu <= 920:
                recent_insect = CropAlert.objects.filter(
                    group=group, alert_type='insect_pressure',
                    gdu_tracker=tracker,
                    title__contains='Corn Borer',
                    triggered_at__gte=timezone.now() - timedelta(days=7),
                ).exists()
                if not recent_insect:
                    alert = CropAlert.objects.create(
                        group=group,
                        gdu_tracker=tracker,
                        alert_type='insect_pressure',
                        severity='warning',
                        title=f"European Corn Borer Window ({tracker.name})",
                        message=(
                            f"Accumulated {gdu:.0f} GDU (base 50°F). First generation "
                            f"European corn borer activity peaks around 800-900 GDU."
                        ),
                        recommendation=(
                            "Scout for shot-hole feeding on leaves and frass at stalk nodes. "
                            "Consider Bt spray timing if population exceeds threshold."
                        ),
                    )
                    new_alerts.append(alert)

    # --- Heat stress ---
    latest = recent_days.first()
    if latest and latest.high_temp_f and latest.high_temp_f > Decimal('95'):
        recent_heat = CropAlert.objects.filter(
            group=group, alert_type='heat_stress',
            triggered_at__gte=timezone.now() - timedelta(days=2),
        ).exists()
        if not recent_heat:
            alert = CropAlert.objects.create(
                group=group,
                alert_type='heat_stress',
                severity='warning',
                title=f"Heat Stress: {latest.high_temp_f}°F recorded",
                message=(
                    f"High temperature of {latest.high_temp_f}°F on {latest.date}. "
                    f"Extended heat above 95°F can cause blossom drop, sunscald, "
                    f"and reduced pollination."
                ),
                recommendation=(
                    "Water deeply in early morning. Apply shade cloth to sensitive crops. "
                    "Mulch to retain soil moisture. Avoid working plants in peak heat."
                ),
            )
            new_alerts.append(alert)

    return new_alerts


def send_alert_emails(group):
    """
    Send email digest of unsent CropAlert and WeatherAlert records.
    Uses Django built-in email infrastructure.
    """
    from apps.weather.models import CropAlert, WeatherAlert
    from apps.planning.models import GardenConfiguration
    from django.contrib.auth.models import User

    config = GardenConfiguration.objects.filter(group=group).first()
    if not config or not config.weather_email_enabled:
        return 0

    # Gather unsent crop alerts
    unsent_crop = CropAlert.objects.filter(
        group=group, email_sent=False,
    ).order_by('-severity', '-triggered_at')

    # Gather unsent weather alerts
    unsent_weather = WeatherAlert.objects.filter(
        group=group, email_sent=False, is_active=True,
    ).order_by('-severity')

    if not unsent_crop.exists() and not unsent_weather.exists():
        return 0

    # Get all users in the group
    recipients = User.objects.filter(
        groups=group, is_active=True,
    ).exclude(email='').values_list('email', flat=True)

    if not recipients:
        logger.warning(f"No email recipients for group {group.name}")
        return 0

    # Build email content
    subject = f"[Farm Weather] {unsent_crop.count() + unsent_weather.count()} Alert(s) - {group.name}"

    # Plain text fallback
    lines = [f"Weather & Crop Alerts for {group.name}", "=" * 50, ""]
    for alert in unsent_weather:
        lines.append(f"🌩 NWS: {alert.event_type} - {alert.headline}")
        lines.append(f"   Severity: {alert.severity}")
        lines.append(f"   {alert.description[:300]}")
        lines.append("")
    for alert in unsent_crop:
        icon = {'critical': '🔴', 'warning': '🟡', 'info': 'ℹ️'}.get(alert.severity, '•')
        lines.append(f"{icon} {alert.title}")
        lines.append(f"   {alert.message[:300]}")
        if alert.recommendation:
            lines.append(f"   Recommendation: {alert.recommendation[:200]}")
        lines.append("")

    text_body = "\n".join(lines)

    try:
        send_mail(
            subject=subject,
            message=text_body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=list(recipients),
            fail_silently=False,
        )
        # Mark as sent
        unsent_crop.update(email_sent=True)
        unsent_weather.update(email_sent=True)
        sent_count = unsent_crop.count() + unsent_weather.count()
        logger.info(f"Sent {sent_count} alert email(s) to {len(recipients)} recipient(s)")

        # Web Push notifications — send to all group members with subscriptions
        try:
            from apps.pwa.push_service import PushService
            group_users = User.objects.filter(groups=group, is_active=True)

            # Build a concise push summary
            all_alerts = list(unsent_weather) + list(unsent_crop)
            if all_alerts:
                first = all_alerts[0]
                push_title = first.title if hasattr(first, 'title') else first.event_type
                total = len(all_alerts)
                push_body = f"{total} alert(s) for {group.name}" if total > 1 else push_title

                for user in group_users:
                    PushService.send(
                        user=user,
                        title="Farm Weather Alert",
                        body=push_body,
                        url='/weather/',
                        tag='weather-alert',
                        require_interaction=True,
                    )
        except Exception as push_err:
            logger.warning(f"Push notifications failed for weather alerts (group {group.name}): {push_err}")

        return sent_count
    except Exception as e:
        logger.error(f"Failed to send alert emails for group {group.name}: {e}")
        return 0
