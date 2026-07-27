from django.contrib import admin
from .models import (
    WeatherObservation, DailyWeatherSummary, HourlyForecast,
    ForecastPeriod, WeatherAlert, GDUTracker, CropAlert,
)


@admin.register(WeatherObservation)
class WeatherObservationAdmin(admin.ModelAdmin):
    list_display = ['group', 'timestamp', 'source', 'temperature_f', 'conditions_text']
    list_filter = ['group', 'source']
    readonly_fields = ['created_at']
    date_hierarchy = 'timestamp'


@admin.register(DailyWeatherSummary)
class DailyWeatherSummaryAdmin(admin.ModelAdmin):
    list_display = ['group', 'date', 'high_temp_f', 'low_temp_f', 'precipitation_in', 'gdu_base50', 'source']
    list_filter = ['group', 'source']
    date_hierarchy = 'date'


@admin.register(HourlyForecast)
class HourlyForecastAdmin(admin.ModelAdmin):
    list_display = ['group', 'forecast_time', 'temperature_f', 'wind_speed_mph', 'conditions_text']
    list_filter = ['group']


@admin.register(ForecastPeriod)
class ForecastPeriodAdmin(admin.ModelAdmin):
    list_display = ['group', 'source', 'period_name', 'temperature', 'short_forecast']
    list_filter = ['group', 'source']


@admin.register(WeatherAlert)
class WeatherAlertAdmin(admin.ModelAdmin):
    list_display = ['group', 'event_type', 'severity', 'headline', 'is_active', 'created_at']
    list_filter = ['group', 'severity', 'is_active']
    readonly_fields = ['created_at']


@admin.register(GDUTracker)
class GDUTrackerAdmin(admin.ModelAdmin):
    list_display = ['group', 'name', 'plant', 'variety', 'planting_date', 'accumulated_gdu', 'is_active']
    list_filter = ['group', 'is_active']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(CropAlert)
class CropAlertAdmin(admin.ModelAdmin):
    list_display = ['group', 'alert_type', 'severity', 'title', 'acknowledged', 'triggered_at']
    list_filter = ['group', 'alert_type', 'severity', 'acknowledged']
    readonly_fields = ['triggered_at']
