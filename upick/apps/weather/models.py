from django.db import models
from django.contrib.auth.models import Group, User
from django.utils.translation import gettext_lazy as _


class WeatherObservation(models.Model):
    """Stores current/recent weather observations from NWS or local station."""
    SOURCE_CHOICES = [
        ('nws', 'National Weather Service'),
        ('open_meteo', 'Open-Meteo'),
        ('local_station', 'Local Weather Station'),
    ]
    
    group = models.ForeignKey(
        Group, on_delete=models.CASCADE, related_name='weather_observations'
    )
    timestamp = models.DateTimeField(help_text=_('Observation timestamp'))
    source = models.CharField(
        max_length=20, choices=SOURCE_CHOICES, default='nws'
    )
    temperature_f = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True,
        help_text=_('Temperature in Fahrenheit')
    )
    humidity_pct = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        help_text=_('Relative humidity percentage')
    )
    dewpoint_f = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True,
        help_text=_('Dewpoint in Fahrenheit')
    )
    wind_speed_mph = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True,
        help_text=_('Wind speed in mph')
    )
    wind_gust_mph = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True,
        help_text=_('Wind gust in mph')
    )
    wind_direction_deg = models.IntegerField(
        null=True, blank=True,
        help_text=_('Wind direction in degrees')
    )
    wind_direction_cardinal = models.CharField(
        max_length=5, blank=True,
        help_text=_('Wind direction cardinal (e.g., NNW)')
    )
    barometric_pressure_inhg = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True,
        help_text=_('Barometric pressure in inHg')
    )
    heat_index_f = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True,
        help_text=_('Heat index in Fahrenheit')
    )
    wind_chill_f = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True,
        help_text=_('Wind chill in Fahrenheit')
    )
    precipitation_in = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True,
        help_text=_('Precipitation in inches')
    )
    conditions_text = models.CharField(
        max_length=200, blank=True,
        help_text=_('Text description of conditions')
    )
    conditions_icon = models.URLField(
        blank=True,
        help_text=_('URL to weather condition icon')
    )
    raw_json = models.JSONField(
        null=True, blank=True,
        help_text=_('Raw API response for debugging')
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['group', '-timestamp']),
            models.Index(fields=['group', 'source', '-timestamp']),
        ]
        verbose_name = _('Weather Observation')
        verbose_name_plural = _('Weather Observations')

    def __str__(self):
        return f"{self.group.name} - {self.timestamp} - {self.temperature_f}°F"


class DailyWeatherSummary(models.Model):
    """One row per day per group — aggregated from observations or historical API."""
    SOURCE_CHOICES = [
        ('nws', 'National Weather Service'),
        ('open_meteo', 'Open-Meteo'),
        ('local_station', 'Local Weather Station'),
        ('calculated', 'Calculated from observations'),
    ]
    
    group = models.ForeignKey(
        Group, on_delete=models.CASCADE, related_name='daily_weather_summaries'
    )
    date = models.DateField(help_text=_('Date of summary'))
    high_temp_f = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True
    )
    low_temp_f = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True
    )
    avg_temp_f = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True
    )
    precipitation_in = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True
    )
    avg_humidity_pct = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True
    )
    avg_wind_speed_mph = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True
    )
    max_wind_gust_mph = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True
    )
    gdu_base50 = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True,
        help_text=_('Growing Degree Units base 50°F')
    )
    gdu_base40 = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True,
        help_text=_('Growing Degree Units base 40°F')
    )
    source = models.CharField(
        max_length=20, choices=SOURCE_CHOICES, default='calculated'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date']
        unique_together = ['group', 'date']
        indexes = [
            models.Index(fields=['group', '-date']),
        ]
        verbose_name = _('Daily Weather Summary')
        verbose_name_plural = _('Daily Weather Summaries')

    def __str__(self):
        return f"{self.group.name} - {self.date} - H:{self.high_temp_f} L:{self.low_temp_f}"


class HourlyForecast(models.Model):
    """Cached hourly forecast data, refreshed each poll cycle."""
    group = models.ForeignKey(
        Group, on_delete=models.CASCADE, related_name='hourly_forecasts'
    )
    forecast_time = models.DateTimeField(help_text=_('Forecast valid time'))
    temperature_f = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True
    )
    humidity_pct = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True
    )
    dewpoint_f = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True
    )
    wind_speed_mph = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True
    )
    wind_gust_mph = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True
    )
    wind_direction_cardinal = models.CharField(
        max_length=5, blank=True
    )
    barometric_pressure_inhg = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True
    )
    precipitation_probability_pct = models.IntegerField(
        null=True, blank=True
    )
    conditions_text = models.CharField(max_length=200, blank=True)
    conditions_icon = models.URLField(blank=True)
    fetched_at = models.DateTimeField(
        auto_now=True,
        help_text=_('When this forecast was last fetched')
    )

    class Meta:
        ordering = ['forecast_time']
        unique_together = ['group', 'forecast_time']
        indexes = [
            models.Index(fields=['group', 'forecast_time']),
        ]
        verbose_name = _('Hourly Forecast')
        verbose_name_plural = _('Hourly Forecasts')

    def __str__(self):
        return f"{self.group.name} - {self.forecast_time} - {self.temperature_f}°F"


class ForecastPeriod(models.Model):
    """Cached NWS 7-day / Open-Meteo extended forecast periods."""
    SOURCE_CHOICES = [
        ('nws', 'National Weather Service'),
        ('open_meteo', 'Open-Meteo'),
    ]
    
    group = models.ForeignKey(
        Group, on_delete=models.CASCADE, related_name='forecast_periods'
    )
    source = models.CharField(
        max_length=20, choices=SOURCE_CHOICES, default='nws'
    )
    period_name = models.CharField(
        max_length=100,
        help_text=_('Period name (e.g., Today, Tonight, Monday)')
    )
    period_number = models.IntegerField(
        help_text=_('Period sequence number')
    )
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    temperature = models.IntegerField(
        help_text=_('Temperature for this period')
    )
    temperature_unit = models.CharField(max_length=1, default='F')
    is_daytime = models.BooleanField(default=True)
    wind_speed = models.CharField(
        max_length=50, blank=True,
        help_text=_('Wind speed description (e.g., "10 to 15 mph")')
    )
    wind_direction = models.CharField(
        max_length=10, blank=True
    )
    short_forecast = models.CharField(
        max_length=200, blank=True,
        help_text=_('Short forecast text')
    )
    detailed_forecast = models.TextField(
        blank=True,
        help_text=_('Detailed forecast text')
    )
    icon_url = models.URLField(blank=True)
    precipitation_probability = models.IntegerField(
        null=True, blank=True
    )
    fetched_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['period_number']
        unique_together = ['group', 'source', 'start_time']
        indexes = [
            models.Index(fields=['group', 'source', 'start_time']),
        ]
        verbose_name = _('Forecast Period')
        verbose_name_plural = _('Forecast Periods')

    def __str__(self):
        return f"{self.group.name} - {self.period_name} - {self.temperature}°{self.temperature_unit}"


class WeatherAlert(models.Model):
    """Active and historical weather alerts from NWS."""
    SEVERITY_CHOICES = [
        ('minor', 'Minor'),
        ('moderate', 'Moderate'),
        ('severe', 'Severe'),
        ('extreme', 'Extreme'),
        ('unknown', 'Unknown'),
    ]
    
    group = models.ForeignKey(
        Group, on_delete=models.CASCADE, related_name='weather_alerts'
    )
    alert_id = models.CharField(
        max_length=200,
        help_text=_('NWS alert identifier')
    )
    event_type = models.CharField(
        max_length=200,
        help_text=_('Alert event type (e.g., Frost Advisory, Tornado Warning)')
    )
    severity = models.CharField(
        max_length=20, choices=SEVERITY_CHOICES, default='unknown'
    )
    urgency = models.CharField(max_length=50, blank=True)
    headline = models.CharField(max_length=500, blank=True)
    description = models.TextField(blank=True)
    instruction = models.TextField(blank=True)
    onset = models.DateTimeField(null=True, blank=True)
    expires = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    email_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ['group', 'alert_id']
        indexes = [
            models.Index(fields=['group', 'is_active']),
            models.Index(fields=['group', '-created_at']),
        ]
        verbose_name = _('Weather Alert')
        verbose_name_plural = _('Weather Alerts')

    def __str__(self):
        return f"{self.event_type} - {self.headline[:50]}"


class GDUTracker(models.Model):
    """Track GDU accumulation for specific crop plantings."""
    group = models.ForeignKey(
        Group, on_delete=models.CASCADE, related_name='gdu_trackers'
    )
    name = models.CharField(
        max_length=200,
        help_text=_('Label for this GDU tracker')
    )
    plant = models.ForeignKey(
        'plants.Plant', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='gdu_trackers',
        help_text=_('Crop being tracked')
    )
    variety = models.ForeignKey(
        'plants.Variety', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='gdu_trackers',
        help_text=_('Variety/hybrid being tracked')
    )
    planting_schedule = models.ForeignKey(
        'schedule.PlantingSchedule', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='gdu_trackers',
        help_text=_('Linked planting schedule')
    )
    planting_date = models.DateField(
        help_text=_('Date crop was planted (GDU accumulation start)')
    )
    base_temp_f = models.DecimalField(
        max_digits=5, decimal_places=1, default=50.0,
        help_text=_('Base temperature for GDU calculation (°F)')
    )
    target_gdu = models.DecimalField(
        max_digits=8, decimal_places=1, null=True, blank=True,
        help_text=_('Target GDU for maturity')
    )
    accumulated_gdu = models.DecimalField(
        max_digits=8, decimal_places=1, default=0,
        help_text=_('Cached accumulated GDU total')
    )
    last_calculated_date = models.DateField(
        null=True, blank=True,
        help_text=_('Last date GDU was calculated through')
    )
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-planting_date']
        indexes = [
            models.Index(fields=['group', 'is_active']),
        ]
        verbose_name = _('GDU Tracker')
        verbose_name_plural = _('GDU Trackers')

    def __str__(self):
        label = self.name
        if self.variety:
            label = f"{self.name} ({self.variety.variety_name})"
        elif self.plant:
            label = f"{self.name} ({self.plant.name})"
        return f"{label} - {self.accumulated_gdu} GDU"

    @property
    def progress_pct(self):
        if self.target_gdu and self.target_gdu > 0:
            return min(100, float(self.accumulated_gdu / self.target_gdu * 100))
        return 0


class CropAlert(models.Model):
    """Generated alerts for pest/disease/frost based on weather + GDU."""
    ALERT_TYPE_CHOICES = [
        ('frost', 'Frost Warning'),
        ('storm', 'Storm Warning'),
        ('weed_pressure', 'Weed Pressure'),
        ('insect_pressure', 'Insect Pressure'),
        ('disease_pressure', 'Disease Pressure'),
        ('heat_stress', 'Heat Stress'),
        ('drought_stress', 'Drought Stress'),
    ]
    SEVERITY_CHOICES = [
        ('info', 'Info'),
        ('warning', 'Warning'),
        ('critical', 'Critical'),
    ]
    
    group = models.ForeignKey(
        Group, on_delete=models.CASCADE, related_name='crop_alerts'
    )
    gdu_tracker = models.ForeignKey(
        GDUTracker, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='crop_alerts',
        help_text=_('Related GDU tracker')
    )
    alert_type = models.CharField(
        max_length=30, choices=ALERT_TYPE_CHOICES
    )
    severity = models.CharField(
        max_length=20, choices=SEVERITY_CHOICES, default='info'
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    recommendation = models.TextField(blank=True)
    triggered_at = models.DateTimeField(auto_now_add=True)
    acknowledged = models.BooleanField(default=False)
    acknowledged_by = models.ForeignKey(
        User, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='acknowledged_crop_alerts'
    )
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    email_sent = models.BooleanField(default=False)

    class Meta:
        ordering = ['-triggered_at']
        indexes = [
            models.Index(fields=['group', '-triggered_at']),
            models.Index(fields=['group', 'acknowledged']),
            models.Index(fields=['group', 'alert_type']),
        ]
        verbose_name = _('Crop Alert')
        verbose_name_plural = _('Crop Alerts')

    def __str__(self):
        return f"{self.get_severity_display()} - {self.title}"
