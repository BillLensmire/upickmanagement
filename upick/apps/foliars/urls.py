from django.urls import path
from django.shortcuts import redirect
from . import views

app_name = 'foliars'

urlpatterns = [
    # FoliarProduct views
    path('products/', views.FoliarProductListView.as_view(), name='foliar_product_list'),
    path('products/create/', views.FoliarProductCreateView.as_view(), name='foliar_product_create'),
    path('products/<int:pk>/', views.FoliarProductDetailView.as_view(), name='foliar_product_detail'),
    path('products/<int:pk>/update/', views.FoliarProductUpdateView.as_view(), name='foliar_product_update'),
    path('products/<int:pk>/delete/', views.FoliarProductDeleteView.as_view(), name='foliar_product_delete'),
    path('products/<int:pk>/duplicate/', views.FoliarProductDuplicateView.as_view(), name='foliar_product_duplicate'),
    
    # FoliarDrenchCrop views
    path('crops/', views.FoliarDrenchCropListView.as_view(), name='foliar_drench_crop_list'),
    path('crops/create/', views.FoliarDrenchCropCreateView.as_view(), name='foliar_drench_crop_create'),
    path('crops/<int:pk>/', views.FoliarDrenchCropDetailView.as_view(), name='foliar_drench_crop_detail'),
    path('crops/<int:pk>/update/', views.FoliarDrenchCropUpdateView.as_view(), name='foliar_drench_crop_update'),
    path('crops/<int:pk>/delete/', views.FoliarDrenchCropDeleteView.as_view(), name='foliar_drench_crop_delete'),
    path('crops/<int:pk>/duplicate/', views.FoliarDrenchCropDuplicateView.as_view(), name='foliar_drench_crop_duplicate'),
    
    # FoliarDrenchRecipe views
    path('recipes/', views.FoliarDrenchRecipeListView.as_view(), name='foliar_drench_recipe_list'),
    path('recipes/create/', views.FoliarDrenchRecipeCreateView.as_view(), name='foliar_drench_recipe_create'),
    path('recipes/<int:pk>/', views.FoliarDrenchRecipeDetailView.as_view(), name='foliar_drench_recipe_detail'),
    path('recipes/<int:pk>/update/', views.FoliarDrenchRecipeUpdateView.as_view(), name='foliar_drench_recipe_update'),
    path('recipes/<int:pk>/delete/', views.FoliarDrenchRecipeDeleteView.as_view(), name='foliar_drench_recipe_delete'),
    path('recipes/<int:pk>/duplicate/', views.FoliarDrenchRecipeDuplicateView.as_view(), name='foliar_drench_recipe_duplicate'),
    path('recipes/export/', views.FoliarDrenchRecipeExportView.as_view(), name='foliar_drench_recipe_export'),
    path('recipes/import/', views.FoliarDrenchRecipeImportView.as_view(), name='foliar_drench_recipe_import'),
    
    # FoliarDrenchRecipeItem views
    path('recipes/<int:recipe_id>/items/add/', views.FoliarDrenchRecipeItemCreateView.as_view(), name='foliar_drench_recipe_item_create'),
    path('recipe-items/<int:pk>/update/', views.FoliarDrenchRecipeItemUpdateView.as_view(), name='foliar_drench_recipe_item_update'),
    path('recipe-items/<int:pk>/delete/', views.FoliarDrenchRecipeItemDeleteView.as_view(), name='foliar_drench_recipe_item_delete'),
    
    # FoliarDrenchInventory views
    path('inventory/', views.FoliarDrenchInventoryListView.as_view(), name='foliar_drench_inventory_list'),
    path('inventory/add/', views.FoliarDrenchInventoryCreateView.as_view(), name='foliar_drench_inventory_create'),
    path('inventory/<int:pk>/update/', views.FoliarDrenchInventoryUpdateView.as_view(), name='foliar_drench_inventory_update'),
    path('inventory/<int:pk>/delete/', views.FoliarDrenchInventoryDeleteView.as_view(), name='foliar_drench_inventory_delete'),
    
    # Product Summary View
    path('product-summary/', views.ProductSummaryView.as_view(), name='product_summary'),
    
    # FoliarDrenchSchedule views
    path('schedules/', views.FoliarDrenchScheduleListView.as_view(), name='foliar_drench_schedule_list'),
    path('schedules/create/', views.FoliarDrenchScheduleCreateView.as_view(), name='foliar_drench_schedule_create'),
    path('schedules/<int:pk>/', views.FoliarDrenchScheduleDetailView.as_view(), name='foliar_drench_schedule_detail'),
    path('schedules/<int:pk>/update/', views.FoliarDrenchScheduleUpdateView.as_view(), name='foliar_drench_schedule_update'),
    path('schedules/<int:pk>/delete/', views.FoliarDrenchScheduleDeleteView.as_view(), name='foliar_drench_schedule_delete'),
    path('schedules/<int:pk>/duplicate/', views.FoliarDrenchScheduleDuplicateView.as_view(), name='foliar_drench_schedule_duplicate'),
    # FoliarDrenchSchedule export/import URLs
    path('schedules/export/', views.FoliarDrenchScheduleExportView.as_view(), name='foliar_drench_schedule_export'),
    path('schedules/import/', views.FoliarDrenchScheduleImportView.as_view(), name='foliar_drench_schedule_import'),
    
    # FoliarDrenchApplicator views
    path('applicators/', views.FoliarDrenchApplicatorListView.as_view(), name='foliar_drench_applicator_list'),
    path('applicators/create/', views.FoliarDrenchApplicatorCreateView.as_view(), name='foliar_drench_applicator_create'),
    path('applicators/<int:pk>/', views.FoliarDrenchApplicatorDetailView.as_view(), name='foliar_drench_applicator_detail'),
    path('applicators/<int:pk>/update/', views.FoliarDrenchApplicatorUpdateView.as_view(), name='foliar_drench_applicator_update'),
    path('applicators/<int:pk>/delete/', views.FoliarDrenchApplicatorDeleteView.as_view(), name='foliar_drench_applicator_delete'),
    path('applicators/<int:pk>/duplicate/', views.FoliarDrenchApplicatorDuplicateView.as_view(), name='foliar_drench_applicator_duplicate'),
    
    # Application Summary View
    path('schedules/application-summary/', views.FoliarDrenchApplicationSummaryView.as_view(), name='foliar_drench_application_summary'),

    # Default redirect to products
    path('', lambda request: redirect('foliars:foliar_product_list'), name='foliars_home'),
]

