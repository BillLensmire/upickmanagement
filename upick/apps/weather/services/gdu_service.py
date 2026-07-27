import logging
from decimal import Decimal
from datetime import date, timedelta
from django.utils import timezone

logger = logging.getLogger(__name__)


def calculate_daily_gdu(high_f, low_f, base_temp_f=Decimal('50'), cap_temp_f=Decimal('86')):
    """
    Calculate Growing Degree Units for a single day using the standard formula.
    GDU = max(0, (min(high, cap) + max(low, base)) / 2 - base)
    
    Default cap of 86°F is used for corn; set cap_temp_f=None to disable.
    """
    if high_f is None or low_f is None:
        return Decimal('0')
    
    high = Decimal(str(high_f))
    low = Decimal(str(low_f))
    base = Decimal(str(base_temp_f))
    
    # Apply cap (e.g., 86°F for corn — temps above this don't accelerate growth)
    if cap_temp_f is not None:
        cap = Decimal(str(cap_temp_f))
        high = min(high, cap)
    
    # Low can't be below base temp for GDU calculation
    low = max(low, base)
    
    avg = (high + low) / Decimal('2')
    gdu = max(Decimal('0'), avg - base)
    
    return round(gdu, 1)


def calculate_gdu_from_summary(daily_summary, base_temp_f=Decimal('50'), cap_temp_f=Decimal('86')):
    """Calculate GDU from a DailyWeatherSummary object."""
    return calculate_daily_gdu(
        daily_summary.high_temp_f,
        daily_summary.low_temp_f,
        base_temp_f,
        cap_temp_f
    )


def recalculate_tracker(tracker):
    """
    Recalculate accumulated GDU for a GDUTracker from planting_date to today.
    Uses DailyWeatherSummary records for the tracker's group.
    Returns the new accumulated GDU total.
    """
    from apps.weather.models import DailyWeatherSummary
    
    today = timezone.localdate()
    summaries = DailyWeatherSummary.objects.filter(
        group=tracker.group,
        date__gte=tracker.planting_date,
        date__lte=today,
    ).order_by('date')
    
    total_gdu = Decimal('0')
    last_date = None
    
    base_temp = tracker.base_temp_f
    # Use 86°F cap for corn-type crops, None for others
    cap_temp = Decimal('86')
    if tracker.plant and tracker.plant.seed_type not in ('CORN',):
        cap_temp = None
    
    for summary in summaries:
        daily_gdu = calculate_daily_gdu(
            summary.high_temp_f,
            summary.low_temp_f,
            base_temp,
            cap_temp
        )
        total_gdu += daily_gdu
        last_date = summary.date
    
    tracker.accumulated_gdu = total_gdu
    tracker.last_calculated_date = last_date
    tracker.save(update_fields=['accumulated_gdu', 'last_calculated_date', 'updated_at'])
    
    return total_gdu


def get_growth_stage_estimate(accumulated_gdu, plant=None):
    """
    Estimate growth stage based on accumulated GDU.
    Returns a descriptive string.
    """
    if plant and plant.seed_type == 'CORN':
        # Corn GDU stage estimates (base 50°F)
        gdu = float(accumulated_gdu)
        if gdu < 120:
            return "Emergence (VE)"
        elif gdu < 200:
            return "V2 - Two leaf collar"
        elif gdu < 350:
            return "V4 - Four leaf collar"
        elif gdu < 475:
            return "V6 - Six leaf collar"
        elif gdu < 610:
            return "V8 - Eight leaf collar"
        elif gdu < 740:
            return "V10 - Growing point above soil"
        elif gdu < 1135:
            return "V12-V17 - Rapid growth, ear development"
        elif gdu < 1400:
            return "VT - Tasseling"
        elif gdu < 1500:
            return "R1 - Silking"
        elif gdu < 1660:
            return "R2 - Blister"
        elif gdu < 1925:
            return "R3 - Milk"
        elif gdu < 2190:
            return "R4 - Dough"
        elif gdu < 2450:
            return "R5 - Dent"
        else:
            return "R6 - Physiological maturity"
    
    # Generic crop stages
    gdu = float(accumulated_gdu)
    if gdu < 100:
        return "Early emergence"
    elif gdu < 300:
        return "Vegetative growth"
    elif gdu < 600:
        return "Active growth"
    elif gdu < 1000:
        return "Reproductive / Flowering"
    elif gdu < 1500:
        return "Fruit development"
    else:
        return "Approaching maturity"
