from django.urls import path
from django.shortcuts import redirect
from . import views

app_name = 'growroom'

urlpatterns = [
    # Dashboard
    path('', views.GrowRoomDashboardView.as_view(), name='dashboard'),
    
    # Ingredients
    path('ingredients/', views.IngredientListView.as_view(), name='ingredient_list'),
    path('ingredients/create/', views.IngredientCreateView.as_view(), name='ingredient_create'),
    path('ingredients/<int:pk>/', views.IngredientDetailView.as_view(), name='ingredient_detail'),
    path('ingredients/<int:pk>/update/', views.IngredientUpdateView.as_view(), name='ingredient_update'),
    path('ingredients/<int:pk>/delete/', views.IngredientDeleteView.as_view(), name='ingredient_delete'),
    
    # Recipes
    path('recipes/', views.RecipeListView.as_view(), name='recipe_list'),
    path('recipes/create/', views.RecipeCreateView.as_view(), name='recipe_create'),
    path('recipes/<int:pk>/', views.RecipeDetailView.as_view(), name='recipe_detail'),
    path('recipes/<int:pk>/update/', views.RecipeUpdateView.as_view(), name='recipe_update'),
    path('recipes/<int:pk>/delete/', views.RecipeDeleteView.as_view(), name='recipe_delete'),
    path('recipes/<int:pk>/duplicate/', views.RecipeDuplicateView.as_view(), name='recipe_duplicate'),
    
    # Recipe Items
    path('recipes/<int:recipe_id>/items/add/', views.RecipeItemCreateView.as_view(), name='recipe_item_create'),
    path('recipe-items/<int:pk>/update/', views.RecipeItemUpdateView.as_view(), name='recipe_item_update'),
    path('recipe-items/<int:pk>/delete/', views.RecipeItemDeleteView.as_view(), name='recipe_item_delete'),
    
    # Tray Types
    path('tray-types/', views.TrayTypeListView.as_view(), name='tray_type_list'),
    path('tray-types/create/', views.TrayTypeCreateView.as_view(), name='tray_type_create'),
    path('tray-types/<int:pk>/', views.TrayTypeDetailView.as_view(), name='tray_type_detail'),
    path('tray-types/<int:pk>/update/', views.TrayTypeUpdateView.as_view(), name='tray_type_update'),
    path('tray-types/<int:pk>/delete/', views.TrayTypeDeleteView.as_view(), name='tray_type_delete'),
    
    # Zones
    path('zones/', views.ZoneListView.as_view(), name='zone_list'),
    path('zones/create/', views.ZoneCreateView.as_view(), name='zone_create'),
    path('zones/<int:pk>/', views.ZoneDetailView.as_view(), name='zone_detail'),
    path('zones/<int:pk>/update/', views.ZoneUpdateView.as_view(), name='zone_update'),
    path('zones/<int:pk>/delete/', views.ZoneDeleteView.as_view(), name='zone_delete'),
    
    # Seeding Plans
    path('seeding-plans/', views.SeedingPlanListView.as_view(), name='seeding_plan_list'),
    path('seeding-plans/create/', views.SeedingPlanCreateView.as_view(), name='seeding_plan_create'),
    path('seeding-plans/<int:pk>/', views.SeedingPlanDetailView.as_view(), name='seeding_plan_detail'),
    path('seeding-plans/<int:pk>/update/', views.SeedingPlanUpdateView.as_view(), name='seeding_plan_update'),
    path('seeding-plans/<int:pk>/delete/', views.SeedingPlanDeleteView.as_view(), name='seeding_plan_delete'),
    
    # Seeding Batches
    path('batches/', views.BatchListView.as_view(), name='batch_list'),
    path('batches/create/', views.BatchCreateView.as_view(), name='batch_create'),
    path('batches/<int:pk>/', views.BatchDetailView.as_view(), name='batch_detail'),
    path('batches/<int:pk>/update/', views.BatchUpdateView.as_view(), name='batch_update'),
    path('batches/<int:pk>/delete/', views.BatchDeleteView.as_view(), name='batch_delete'),
    
    # Equipment
    path('equipment/', views.EquipmentListView.as_view(), name='equipment_list'),
    path('equipment/create/', views.EquipmentCreateView.as_view(), name='equipment_create'),
    path('equipment/<int:pk>/', views.EquipmentDetailView.as_view(), name='equipment_detail'),
    path('equipment/<int:pk>/update/', views.EquipmentUpdateView.as_view(), name='equipment_update'),
    path('equipment/<int:pk>/delete/', views.EquipmentDeleteView.as_view(), name='equipment_delete'),
    
    # Ingredient Inventory
    path('ingredient-inventory/', views.IngredientInventoryListView.as_view(), name='ingredient_inventory_list'),
    path('ingredient-inventory/create/', views.IngredientInventoryCreateView.as_view(), name='ingredient_inventory_create'),
    path('ingredient-inventory/<int:pk>/update/', views.IngredientInventoryUpdateView.as_view(), name='ingredient_inventory_update'),
    path('ingredient-inventory/<int:pk>/delete/', views.IngredientInventoryDeleteView.as_view(), name='ingredient_inventory_delete'),
    
    # Tray Inventory
    path('tray-inventory/', views.TrayInventoryListView.as_view(), name='tray_inventory_list'),
    path('tray-inventory/create/', views.TrayInventoryCreateView.as_view(), name='tray_inventory_create'),
    path('tray-inventory/<int:pk>/update/', views.TrayInventoryUpdateView.as_view(), name='tray_inventory_update'),
    path('tray-inventory/<int:pk>/delete/', views.TrayInventoryDeleteView.as_view(), name='tray_inventory_delete'),
    
    # Soil Mix Batches
    path('soil-mix-batches/', views.SoilMixBatchListView.as_view(), name='soil_mix_batch_list'),
    path('soil-mix-batches/create/', views.SoilMixBatchCreateView.as_view(), name='soil_mix_batch_create'),
    path('soil-mix-batches/<int:pk>/delete/', views.SoilMixBatchDeleteView.as_view(), name='soil_mix_batch_delete'),
]
