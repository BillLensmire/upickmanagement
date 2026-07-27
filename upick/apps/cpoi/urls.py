from django.urls import path
from . import views

app_name = 'cpoi'

urlpatterns = [
    path('', views.CriticalPointInfluenceListView.as_view(), name='cpoi_list'),
    
    path('categories/', views.PlantCategoryListView.as_view(), name='category_list'),
    path('category/<int:pk>/', views.PlantCategoryDetailView.as_view(), name='category_detail'),
    path('category/add/', views.PlantCategoryCreateView.as_view(), name='category_add'),
    path('category/<int:pk>/edit/', views.PlantCategoryUpdateView.as_view(), name='category_edit'),
    path('category/<int:pk>/delete/', views.PlantCategoryDeleteView.as_view(), name='category_delete'),
    
    path('plant-types/', views.PlantTypeListView.as_view(), name='plant_type_list'),
    path('plant-type/<int:pk>/', views.PlantTypeDetailView.as_view(), name='plant_type_detail'),
    path('plant-type/add/', views.PlantTypeCreateView.as_view(), name='plant_type_add'),
    path('plant-type/<int:pk>/edit/', views.PlantTypeUpdateView.as_view(), name='plant_type_edit'),
    path('plant-type/<int:pk>/delete/', views.PlantTypeDeleteView.as_view(), name='plant_type_delete'),
    
    path('cpoi/<int:pk>/', views.CriticalPointInfluenceDetailView.as_view(), name='cpoi_detail'),
    path('cpoi/add/', views.CriticalPointInfluenceCreateView.as_view(), name='cpoi_add'),
    path('cpoi/<int:pk>/edit/', views.CriticalPointInfluenceUpdateView.as_view(), name='cpoi_edit'),
    path('cpoi/<int:pk>/delete/', views.CriticalPointInfluenceDeleteView.as_view(), name='cpoi_delete'),
    
    path('growth-phases/', views.GrowthPhaseListView.as_view(), name='growth_phase_list'),
    path('growth-phase/<int:pk>/', views.GrowthPhaseDetailView.as_view(), name='growth_phase_detail'),
    path('growth-phase/add/', views.GrowthPhaseCreateView.as_view(), name='growth_phase_add'),
    path('growth-phase/<int:pk>/edit/', views.GrowthPhaseUpdateView.as_view(), name='growth_phase_edit'),
    path('growth-phase/<int:pk>/delete/', views.GrowthPhaseDeleteView.as_view(), name='growth_phase_delete'),
    
    path('health-levels/', views.PlantHealthLevelListView.as_view(), name='health_level_list'),
    path('health-level/<int:pk>/', views.PlantHealthLevelDetailView.as_view(), name='health_level_detail'),
    path('health-level/add/', views.PlantHealthLevelCreateView.as_view(), name='health_level_add'),
    path('health-level/<int:pk>/edit/', views.PlantHealthLevelUpdateView.as_view(), name='health_level_edit'),
    path('health-level/<int:pk>/delete/', views.PlantHealthLevelDeleteView.as_view(), name='health_level_delete'),
    
    path('interactions/', views.MineralInteractionListView.as_view(), name='interaction_list'),
    path('interaction/<int:pk>/', views.MineralInteractionDetailView.as_view(), name='interaction_detail'),
    path('interaction/add/', views.MineralInteractionCreateView.as_view(), name='interaction_add'),
    path('interaction/<int:pk>/edit/', views.MineralInteractionUpdateView.as_view(), name='interaction_edit'),
    path('interaction/<int:pk>/delete/', views.MineralInteractionDeleteView.as_view(), name='interaction_delete'),
    
    path('application-methods/', views.ApplicationMethodListView.as_view(), name='application_method_list'),
    path('application-method/<int:pk>/', views.ApplicationMethodDetailView.as_view(), name='application_method_detail'),
    path('application-method/add/', views.ApplicationMethodCreateView.as_view(), name='application_method_add'),
    path('application-method/<int:pk>/edit/', views.ApplicationMethodUpdateView.as_view(), name='application_method_edit'),
    path('application-method/<int:pk>/delete/', views.ApplicationMethodDeleteView.as_view(), name='application_method_delete'),
    
    path('import/annual/', views.import_annual_data_view, name='import_annual_data'),
    path('import/perennial/', views.import_perennial_data_view, name='import_perennial_data'),
    path('plant-type/<int:pk>/duplicate/', views.duplicate_plant_type_view, name='plant_type_duplicate'),
]
