from django.urls import path
from . import views
from apps.produceplanner.models import ProducePlanOverview
app_name = 'produceplanner'

urlpatterns = [
    path('', views.ProducePlanOverviewListView.as_view(), name='overview_list'),
    path('create/', views.ProducePlanOverviewCreateView.as_view(), name='overview_create'),
    path('<int:pk>/', views.ProducePlanOverviewDetailView.as_view(), name='overview_detail'),
    path('<int:pk>/edit/', views.ProducePlanOverviewUpdateView.as_view(), name='overview_update'),
    path('<int:pk>/duplicate/', views.ProducePlanOverviewDuplicateView.as_view(), name='overview_duplicate'),
    path('report/<int:overview_id>/', views.produce_availability_report, name='produce_availability_report'),
    path('produce/<int:pk>/delete/', views.ProducePlanDeleteView2.as_view(), name='produceplan_delete2'),
    
    # UpickConfiguration URLs
    path('configurations/', views.UpickConfigurationListView.as_view(), name='upick_configuration_list'),
    path('configurations/create/', views.UpickConfigurationCreateView.as_view(), name='upick_configuration_create'),
    path('configurations/<int:pk>/', views.UpickConfigurationDetailView.as_view(), name='upick_configuration_detail'),
    path('configurations/<int:pk>/edit/', views.UpickConfigurationUpdateView.as_view(), name='upick_configuration_update'),
    path('configurations/<int:pk>/duplicate/', views.UpickConfigurationDuplicateView.as_view(), name='upick_configuration_duplicate'),
    path('configurations/<int:pk>/delete/', views.UpickConfigurationDeleteView.as_view(), name='upick_configuration_delete'),
    
    # UpickEstPlantHarvestPerPick URLs
    path('configurations/<int:config_id>/harvest-estimates/create/', views.UpickEstPlantHarvestPerPickCreateView.as_view(), name='upick_harvest_estimate_create'),
    path('harvest-estimates/<int:pk>/edit/', views.UpickEstPlantHarvestPerPickUpdateView.as_view(), name='upick_harvest_estimate_update'),
    path('harvest-estimates/<int:pk>/delete/', views.UpickEstPlantHarvestPerPickDeleteView.as_view(), name='upick_harvest_estimate_delete'),
    
    # UpickDay URLs
    path('configurations/<int:config_id>/pick-days/create/', views.UpickDayCreateView.as_view(), name='upick_day_create'),
    path('pick-days/<int:pk>/edit/', views.UpickDayUpdateView.as_view(), name='upick_day_update'),
    path('pick-days/<int:pk>/delete/', views.UpickDayDeleteView.as_view(), name='upick_day_delete'),
    
    # UpickSeasonPass URLs
    path('configurations/<int:config_id>/season-passes/create/', views.UpickSeasonPassCreateView.as_view(), name='upick_season_pass_create'),
    path('season-passes/<int:pk>/edit/', views.UpickSeasonPassUpdateView.as_view(), name='upick_season_pass_update'),
    path('season-passes/<int:pk>/delete/', views.UpickSeasonPassDeleteView.as_view(), name='upick_season_pass_delete'),
    
    # Calculate Estimated Plants
    path('configurations/<int:config_id>/calculate-estimated-plants/', views.CalculateEstimatedPlantsView.as_view(), name='calculate_estimated_plants_needed'),

    # PDF Reports
    path('configurations/<int:config_id>/pdf/', views.ProducePlanPDFView.as_view(), name='produceplan_pdf'),
    path('configurations/<int:config_id>/plant-estimate-pdf/', views.UpickPlantEstimatePDFView.as_view(), name='upick_plant_estimate_pdf'),
]