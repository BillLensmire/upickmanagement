from django.urls import path
from . import views

app_name = 'chemistry'

urlpatterns = [
    path('', views.ChemistryHomeView.as_view(), name='home'),
    
    path('materials/', views.MaterialListView.as_view(), name='material_list'),
    path('materials/add/', views.MaterialCreateView.as_view(), name='material_create'),
    path('materials/<int:pk>/edit/', views.MaterialUpdateView.as_view(), name='material_update'),
    path('materials/<int:pk>/delete/', views.MaterialDeleteView.as_view(), name='material_delete'),
    
    path('ratios/', views.ChelationRatioListView.as_view(), name='ratio_list'),
    path('ratios/add/', views.ChelationRatioCreateView.as_view(), name='ratio_create'),
    path('ratios/<int:pk>/edit/', views.ChelationRatioUpdateView.as_view(), name='ratio_update'),
    path('ratios/<int:pk>/delete/', views.ChelationRatioDeleteView.as_view(), name='ratio_delete'),
    
    path('calculator/', views.ChelationCalculatorView.as_view(), name='calculator'),
    path('calculator/pdf/', views.ChelationCalculationPDFView.as_view(), name='calculator_pdf'),
    path('calculator/get-ratio/', views.GetRatioAjaxView.as_view(), name='get_ratio'),
    
    path('calculations/', views.ChelationCalculationListView.as_view(), name='calculation_list'),
    path('calculations/<int:pk>/delete/', views.ChelationCalculationDeleteView.as_view(), name='calculation_delete'),
    
    path('foliar-recommendations/', views.FoliarRecommendationListView.as_view(), name='foliar_recommendation_list'),
    path('foliar-recommendations/add/', views.FoliarRecommendationCreateView.as_view(), name='foliar_recommendation_create'),
    path('foliar-recommendations/<int:pk>/edit/', views.FoliarRecommendationUpdateView.as_view(), name='foliar_recommendation_update'),
    path('foliar-recommendations/<int:pk>/delete/', views.FoliarRecommendationDeleteView.as_view(), name='foliar_recommendation_delete'),
    
    path('instructions/', views.CalculationInstructionListView.as_view(), name='instruction_list'),
    path('instructions/add/', views.CalculationInstructionCreateView.as_view(), name='instruction_create'),
    path('instructions/<int:pk>/edit/', views.CalculationInstructionUpdateView.as_view(), name='instruction_update'),
    path('instructions/<int:pk>/delete/', views.CalculationInstructionDeleteView.as_view(), name='instruction_delete'),
    
    path('purchases/', views.MaterialPurchaseListView.as_view(), name='purchase_list'),
    path('purchases/add/', views.MaterialPurchaseCreateView.as_view(), name='purchase_create'),
    path('purchases/<int:pk>/edit/', views.MaterialPurchaseUpdateView.as_view(), name='purchase_update'),
    path('purchases/<int:pk>/delete/', views.MaterialPurchaseDeleteView.as_view(), name='purchase_delete'),
    path('materials/<int:pk>/purchase-history/', views.MaterialPurchaseHistoryView.as_view(), name='material_purchase_history'),
]
