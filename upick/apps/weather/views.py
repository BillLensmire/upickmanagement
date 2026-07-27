from django.shortcuts import redirect, get_object_or_404
from django.views.generic import TemplateView, ListView, CreateView, UpdateView, View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.contrib import messages
from django.http import JsonResponse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
import json
from datetime import timedelta, date
from decimal import Decimal
from .models import (
    WeatherObservation, DailyWeatherSummary, HourlyForecast,
    ForecastPeriod, WeatherAlert, GDUTracker, CropAlert,
)
from .forms import WeatherLocationForm, GDUTrackerForm
from apps.planning.models import GardenConfiguration
from .services import gdu_service
from .services import openmeteo_service


class GroupRequiredMixin:
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('authentication:login')
        if not request.user.groups.exists():
            messages.error(request, _('You must be assigned to a group to access this page.'))
            return redirect('home')
        return super().dispatch(request, *args, **kwargs)

    def get_group(self):
        return self.request.user.groups.first()

    def get_config(self):
        return GardenConfiguration.objects.filter(group=self.get_group()).first()


class WeatherNavMixin:
    """Adds common weather nav context to all weather views."""
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        group = self.get_group()
        config = self.get_config()
        context['weather_configured'] = bool(
            config and config.latitude and config.longitude and config.nws_grid_office
        )
        context['active_alert_count'] = WeatherAlert.objects.filter(
            group=group, is_active=True
        ).count()
        context['unack_crop_alert_count'] = CropAlert.objects.filter(
            group=group, acknowledged=False
        ).count()
        return context


class WeatherDashboardView(LoginRequiredMixin, GroupRequiredMixin, WeatherNavMixin, TemplateView):
    template_name = 'weather/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        group = self.get_group()
        config = self.get_config()

        if not context['weather_configured']:
            context['title'] = 'Weather Dashboard — Setup Required'
            return context

        context['title'] = 'Weather Dashboard'
        context['config'] = config

        # Current observation
        context['current'] = WeatherObservation.objects.filter(
            group=group
        ).first()

        # Today's forecast periods (NWS)
        now = timezone.now()
        context['today_periods'] = ForecastPeriod.objects.filter(
            group=group, source='nws',
            start_time__date=now.date(),
        ).order_by('period_number')[:2]

        # 5-day forecast
        context['forecast_5day'] = ForecastPeriod.objects.filter(
            group=group, source='nws', is_daytime=True,
        ).order_by('period_number')[:5]

        # Active NWS alerts
        context['nws_alerts'] = WeatherAlert.objects.filter(
            group=group, is_active=True,
        ).order_by('-severity')[:5]

        # Recent crop alerts (unacknowledged)
        context['crop_alerts'] = CropAlert.objects.filter(
            group=group, acknowledged=False,
        ).order_by('-severity', '-triggered_at')[:5]

        # Radar URL
        if config.nws_radar_station:
            context['radar_url'] = (
                f"https://radar.weather.gov/ridge/standard/"
                f"{config.nws_radar_station}_loop.gif"
            )

        return context


class WeatherHourlyView(LoginRequiredMixin, GroupRequiredMixin, WeatherNavMixin, TemplateView):
    template_name = 'weather/hourly.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = '48-Hour Forecast'
        group = self.get_group()

        now = timezone.now()
        context['hourly'] = HourlyForecast.objects.filter(
            group=group,
            forecast_time__gte=now,
            forecast_time__lte=now + timedelta(hours=48),
        ).order_by('forecast_time')

        return context


class WeatherForecastView(LoginRequiredMixin, GroupRequiredMixin, WeatherNavMixin, TemplateView):
    template_name = 'weather/forecast.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Extended Forecast'
        group = self.get_group()
        config = self.get_config()

        # NWS 7-day (14 periods)
        context['nws_periods'] = ForecastPeriod.objects.filter(
            group=group, source='nws',
        ).order_by('period_number')

        # NWS daytime only for card view
        context['nws_daytime'] = ForecastPeriod.objects.filter(
            group=group, source='nws', is_daytime=True,
        ).order_by('period_number')

        # Open-Meteo extended (up to 16 days)
        context['extended_periods'] = ForecastPeriod.objects.filter(
            group=group, source='open_meteo',
        ).order_by('start_time')

        # Active tab from query param
        context['active_tab'] = self.request.GET.get('tab', '7day')

        return context


class WeatherHistoricalView(LoginRequiredMixin, GroupRequiredMixin, WeatherNavMixin, TemplateView):
    template_name = 'weather/historical.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Historical Weather Data'
        group = self.get_group()

        # Available years
        years_qs = DailyWeatherSummary.objects.filter(
            group=group
        ).dates('date', 'year', order='DESC')
        context['available_years'] = [d.year for d in years_qs]

        # Selected year(s)
        selected_year = self.request.GET.get('year')
        compare_year = self.request.GET.get('compare')

        current_year = date.today().year
        if selected_year:
            try:
                selected_year = int(selected_year)
            except ValueError:
                selected_year = current_year
        else:
            selected_year = current_year

        context['selected_year'] = selected_year
        context['compare_year'] = int(compare_year) if compare_year else None

        # Data for selected year
        daily_data = list(DailyWeatherSummary.objects.filter(
            group=group,
            date__year=selected_year,
        ).order_by('date'))

        # Build comparison lookup by month-day
        if compare_year:
            try:
                compare_year_int = int(compare_year)
                compare_qs = DailyWeatherSummary.objects.filter(
                    group=group,
                    date__year=compare_year_int,
                )
                compare_lookup = {
                    (d.date.month, d.date.day): d for d in compare_qs
                }
                # Attach comparison data to each day
                for day in daily_data:
                    key = (day.date.month, day.date.day)
                    day.compare = compare_lookup.get(key)
            except (ValueError, TypeError):
                pass

        context['daily_data'] = daily_data
        return context


class GDUTrackerListView(LoginRequiredMixin, GroupRequiredMixin, WeatherNavMixin, ListView):
    model = GDUTracker
    template_name = 'weather/gdu.html'
    context_object_name = 'trackers'

    def get_queryset(self):
        return GDUTracker.objects.filter(
            group=self.get_group(), is_active=True,
        ).select_related('plant', 'variety')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'GDU Tracker'
        # Add growth stage estimates
        for tracker in context['trackers']:
            tracker.growth_stage = gdu_service.get_growth_stage_estimate(
                tracker.accumulated_gdu, tracker.plant
            )
        return context


class GDUTrackerCreateView(LoginRequiredMixin, GroupRequiredMixin, WeatherNavMixin, CreateView):
    model = GDUTracker
    form_class = GDUTrackerForm
    template_name = 'weather/gdu_form.html'
    success_url = reverse_lazy('weather:gdu_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs

    def form_valid(self, form):
        form.instance.group = self.get_group()
        messages.success(self.request, _('GDU tracker created successfully.'))
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Add GDU Tracker'
        return context


class GDUTrackerUpdateView(LoginRequiredMixin, GroupRequiredMixin, WeatherNavMixin, UpdateView):
    model = GDUTracker
    form_class = GDUTrackerForm
    template_name = 'weather/gdu_form.html'
    success_url = reverse_lazy('weather:gdu_list')

    def get_queryset(self):
        return GDUTracker.objects.filter(group=self.get_group())

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['group'] = self.get_group()
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, _('GDU tracker updated successfully.'))
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Edit GDU Tracker'
        return context


class GDUTrackerDeleteView(LoginRequiredMixin, GroupRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        tracker = get_object_or_404(
            GDUTracker, pk=kwargs['pk'], group=self.get_group()
        )
        tracker.is_active = False
        tracker.save()
        messages.success(request, _('GDU tracker deactivated.'))
        return redirect('weather:gdu_list')


class CropAlertListView(LoginRequiredMixin, GroupRequiredMixin, WeatherNavMixin, TemplateView):
    template_name = 'weather/alerts.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Weather & Crop Alerts'
        group = self.get_group()

        # Active NWS alerts
        context['nws_alerts'] = WeatherAlert.objects.filter(
            group=group, is_active=True,
        ).order_by('-severity', '-created_at')

        # Unacknowledged crop alerts
        context['active_crop_alerts'] = CropAlert.objects.filter(
            group=group, acknowledged=False,
        ).order_by('-severity', '-triggered_at')

        # Recent acknowledged alerts
        context['recent_acknowledged'] = CropAlert.objects.filter(
            group=group, acknowledged=True,
        ).order_by('-triggered_at')[:20]

        return context


class CropAlertAcknowledgeView(LoginRequiredMixin, GroupRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        alert = get_object_or_404(
            CropAlert, pk=kwargs['pk'], group=self.get_group()
        )
        alert.acknowledged = True
        alert.acknowledged_by = request.user
        alert.acknowledged_at = timezone.now()
        alert.save()
        messages.success(request, _('Alert acknowledged.'))
        return redirect('weather:alerts')


class WeatherConfigView(LoginRequiredMixin, GroupRequiredMixin, WeatherNavMixin, TemplateView):
    template_name = 'weather/config.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Weather Configuration'
        config = GardenConfiguration.get_settings_group(self.get_group())
        context['form'] = WeatherLocationForm(instance=config)
        context['config'] = config
        return context

    def post(self, request, *args, **kwargs):
        config = GardenConfiguration.get_settings_group(self.get_group())
        form = WeatherLocationForm(request.POST, instance=config)
        if form.is_valid():
            config = form.save(commit=False)

            # Auto-resolve NWS grid data from lat/lon
            if config.latitude and config.longitude:
                from .services import nws_service
                metadata = nws_service.get_point_metadata(
                    float(config.latitude), float(config.longitude)
                )
                if metadata:
                    config.nws_grid_office = metadata.get('grid_office', '')
                    config.nws_grid_x = metadata.get('grid_x')
                    config.nws_grid_y = metadata.get('grid_y')
                    config.nws_station_id = metadata.get('station_id', '')
                    config.nws_radar_station = metadata.get('radar_station', '')
                    config.nws_county_zone = metadata.get('county_zone', '')
                    if not config.city and metadata.get('city'):
                        config.city = metadata['city']
                    if not config.state and metadata.get('state'):
                        config.state = metadata['state']
                    messages.success(
                        request,
                        _(f'Location configured. NWS Office: {config.nws_grid_office}, '
                          f'Station: {config.nws_station_id}')
                    )
                else:
                    messages.warning(
                        request,
                        _('Location saved but could not resolve NWS grid data. '
                          'Check your latitude/longitude.')
                    )

            config.save()
            return redirect('weather:config')

        context = self.get_context_data()
        context['form'] = form
        return self.render_to_response(context)


class WeatherVisualForecastView(LoginRequiredMixin, GroupRequiredMixin, WeatherNavMixin, TemplateView):
    template_name = 'weather/visual_forecast.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Visual Forecast'
        config = self.get_config()

        if not context['weather_configured']:
            return context

        data = openmeteo_service.get_visual_forecast(
            config.latitude, config.longitude, days=10
        )

        daily_cards = data.get('daily', [])
        for daily_card in daily_cards:
            raw_date = daily_card.get('date')
            try:
                parsed_date = date.fromisoformat(raw_date)
                daily_card['display_date'] = f"{parsed_date:%a} {parsed_date.month}/{parsed_date.day}"
            except (TypeError, ValueError):
                daily_card['display_date'] = raw_date

        context['daily_cards'] = daily_cards

        hourly = data.get('hourly', {})
        context['hourly_json'] = json.dumps({
            'times': hourly.get('times', []),
            'temperature_f': hourly.get('temperature_f', []),
            'cloud_cover_pct': hourly.get('cloud_cover_pct', []),
            'precip_probability_pct': hourly.get('precip_probability_pct', []),
            'snow_probability_pct': hourly.get('snow_probability_pct', []),
            'wind_speed_mph': hourly.get('wind_speed_mph', []),
            'wind_direction_deg': hourly.get('wind_direction_deg', []),
        })
        context['daily_json'] = json.dumps(daily_cards)

        return context


class WeatherObservationAPIView(APIView):
    """
    DRF endpoint for future Raspberry Pi local weather station.
    POST weather observations from a local station.
    """
    def post(self, request, *args, **kwargs):
        if not request.user.groups.exists():
            return Response(
                {'error': 'User must belong to a group'},
                status=status.HTTP_403_FORBIDDEN
            )
        group = request.user.groups.first()

        required_fields = ['timestamp', 'temperature_f']
        for field in required_fields:
            if field not in request.data:
                return Response(
                    {'error': f'Missing required field: {field}'},
                    status=status.HTTP_400_BAD_REQUEST
                )

        try:
            obs = WeatherObservation.objects.create(
                group=group,
                source='local_station',
                timestamp=request.data['timestamp'],
                temperature_f=request.data.get('temperature_f'),
                humidity_pct=request.data.get('humidity_pct'),
                dewpoint_f=request.data.get('dewpoint_f'),
                wind_speed_mph=request.data.get('wind_speed_mph'),
                wind_gust_mph=request.data.get('wind_gust_mph'),
                wind_direction_deg=request.data.get('wind_direction_deg'),
                wind_direction_cardinal=request.data.get('wind_direction_cardinal', ''),
                barometric_pressure_inhg=request.data.get('barometric_pressure_inhg'),
                heat_index_f=request.data.get('heat_index_f'),
                wind_chill_f=request.data.get('wind_chill_f'),
                precipitation_in=request.data.get('precipitation_in'),
                conditions_text=request.data.get('conditions_text', ''),
                raw_json=request.data,
            )
            return Response(
                {'status': 'ok', 'observation_id': obs.id},
                status=status.HTTP_201_CREATED
            )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
