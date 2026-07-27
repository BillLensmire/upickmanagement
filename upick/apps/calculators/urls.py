from django.urls import path
from . import views

app_name = 'calculators'

urlpatterns = [
    path('rainfall-boron/', views.BoronCalculatorView.as_view(), name='rainfall_boron_calculator'),
    path('rainfall-boron/pdf/', views.BoronCalculationPDFView.as_view(), name='rainfall_boron_calculator_pdf'),
    path('rainfall-boron/<int:pk>/delete/', views.BoronCalculationDeleteView.as_view(), name='rainfall_boron_calculation_delete'),
    path('soil-boron/', views.SoilBoronCalculatorView.as_view(), name='soil_boron_calculator'),
    path('soil-boron/pdf/', views.SoilBoronCalculationPDFView.as_view(), name='soil_boron_calculator_pdf'),
    path('soil-boron/<int:pk>/delete/', views.SoilBoronCalculationDeleteView.as_view(), name='soil_boron_calculation_delete'),
    path('boron-sources/', views.BoronSourceListView.as_view(), name='boron_source_list'),
    path('boron-sources/add/', views.BoronSourceCreateView.as_view(), name='boron_source_create'),
    path('boron-sources/<int:pk>/edit/', views.BoronSourceUpdateView.as_view(), name='boron_source_update'),
    path('boron-sources/<int:pk>/delete/', views.BoronSourceDeleteView.as_view(), name='boron_source_delete'),

    # Plant Families
    path('plant-families/', views.PlantFamilyListView.as_view(), name='plantfamily_list'),
    path('plant-families/add/', views.PlantFamilyCreateView.as_view(), name='plantfamily_create'),
    path('plant-families/<int:pk>/edit/', views.PlantFamilyUpdateView.as_view(), name='plantfamily_update'),
    path('plant-families/<int:pk>/delete/', views.PlantFamilyDeleteView.as_view(), name='plantfamily_delete'),

    # Cover Crop Calculator
    path('covercrop/', views.CoverCropCalculatorView.as_view(), name='covercrop_calculator'),
    path('covercrop/pdf/', views.CoverCropCalculationPDFView.as_view(), name='covercrop_calculator_pdf'),

    # Cover Crop Seeds
    path('covercrop/seeds/', views.CoverCropSeedListView.as_view(), name='covercrop_seed_list'),
    path('covercrop/seeds/add/', views.CoverCropSeedCreateView.as_view(), name='covercrop_seed_create'),
    path('covercrop/seeds/<int:pk>/', views.CoverCropSeedDetailView.as_view(), name='covercrop_seed_detail'),
    path('covercrop/seeds/<int:pk>/edit/', views.CoverCropSeedUpdateView.as_view(), name='covercrop_seed_update'),
    path('covercrop/seeds/<int:pk>/delete/', views.CoverCropSeedDeleteView.as_view(), name='covercrop_seed_delete'),

    # Cover Crop Seed Purchases
    path('covercrop/seeds/<int:seed_id>/purchase/add/', views.CoverCropSeedPurchaseCreateView.as_view(), name='covercrop_seed_purchase_create'),
    path('covercrop/purchases/<int:pk>/edit/', views.CoverCropSeedPurchaseUpdateView.as_view(), name='covercrop_seed_purchase_update'),
    path('covercrop/purchases/<int:pk>/delete/', views.CoverCropSeedPurchaseDeleteView.as_view(), name='covercrop_seed_purchase_delete'),

    # Cover Crop Recipes
    path('covercrop/recipes/', views.CoverCropRecipeListView.as_view(), name='covercrop_recipe_list'),
    path('covercrop/recipes/add/', views.CoverCropRecipeCreateView.as_view(), name='covercrop_recipe_create'),
    path('covercrop/recipes/<int:pk>/', views.CoverCropRecipeDetailView.as_view(), name='covercrop_recipe_detail'),
    path('covercrop/recipes/<int:pk>/edit/', views.CoverCropRecipeUpdateView.as_view(), name='covercrop_recipe_update'),
    path('covercrop/recipes/<int:pk>/delete/', views.CoverCropRecipeDeleteView.as_view(), name='covercrop_recipe_delete'),
    path('covercrop/recipes/<int:pk>/duplicate/', views.CoverCropRecipeDuplicateView.as_view(), name='covercrop_recipe_duplicate'),

    # Cover Crop Recipe Items
    path('covercrop/recipes/<int:recipe_id>/items/add/', views.CoverCropRecipeItemCreateView.as_view(), name='covercrop_recipe_item_create'),
    path('covercrop/items/<int:pk>/edit/', views.CoverCropRecipeItemUpdateView.as_view(), name='covercrop_recipe_item_update'),
    path('covercrop/items/<int:pk>/delete/', views.CoverCropRecipeItemDeleteView.as_view(), name='covercrop_recipe_item_delete'),
]
