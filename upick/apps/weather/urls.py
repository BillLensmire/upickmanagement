from django.urls import path
from . import views

app_name = 'weather'

urlpatterns = [
    path('', views.WeatherDashboardView.as_view(), name='dashboard'),
    path('hourly/', views.WeatherHourlyView.as_view(), name='hourly'),
    path('forecast/', views.WeatherForecastView.as_view(), name='forecast'),
    path('visual/', views.WeatherVisualForecastView.as_view(), name='visual_forecast'),
    path('historical/', views.WeatherHistoricalView.as_view(), name='historical'),
    path('gdu/', views.GDUTrackerListView.as_view(), name='gdu_list'),
    path('gdu/add/', views.GDUTrackerCreateView.as_view(), name='gdu_create'),
    path('gdu/<int:pk>/edit/', views.GDUTrackerUpdateView.as_view(), name='gdu_update'),
    path('gdu/<int:pk>/delete/', views.GDUTrackerDeleteView.as_view(), name='gdu_delete'),
    path('alerts/', views.CropAlertListView.as_view(), name='alerts'),
    path('alerts/<int:pk>/acknowledge/', views.CropAlertAcknowledgeView.as_view(), name='alert_acknowledge'),
    path('config/', views.WeatherConfigView.as_view(), name='config'),
    path('api/observation/', views.WeatherObservationAPIView.as_view(), name='api_observation'),
]
