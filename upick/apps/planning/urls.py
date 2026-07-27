from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
from .views import GardenConfigurationDetailView, GardenConfigurationUpdateView, GetVarietiesByPlant
from .api.views import AnnualPlantPurchaseItemViewSet

app_name = 'planning'

router = DefaultRouter()
router.register(r'api/purchase-items', AnnualPlantPurchaseItemViewSet, basename='purchase-item')

urlpatterns = [
    # Garden Configuration URLs
    # there should only be one garden configuration record per user group
    path('garden-configuration/', GardenConfigurationDetailView.as_view(), name='garden-configuration'),
    path('garden-configuration/<int:pk>/edit/', GardenConfigurationUpdateView.as_view(), name='garden-configuration-edit'),
    
    # Supplier URLs
    path('supplier/', views.SupplierListView.as_view(), name='supplier_list'),
    path('supplier/add/', views.SupplierCreateView.as_view(), name='supplier_add'),
    path('supplier/<int:pk>/', views.SupplierDetailView.as_view(), name='supplier_detail'),
    path('supplier/<int:pk>/edit/', views.SupplierUpdateView.as_view(), name='supplier_edit'),
    path('supplier/<int:pk>/delete/', views.SupplierDeleteView.as_view(), name='supplier_delete'),
    
    # Annual Plant Purchase Record URLs
    path('annual-purchase-records/', views.AnnualPurchaseRecordListView.as_view(), name='annual_purchase_record_list'),
    path('annual-purchase-records/add/', views.AnnualPurchaseRecordCreateView.as_view(), name='annual_purchase_record_create'),
    path('annual-purchase-records/<int:pk>/', views.AnnualPurchaseRecordDetailView.as_view(), name='annual_purchase_record_detail'),
    path('annual-purchase-records/<int:pk>/edit/', views.AnnualPurchaseRecordUpdateView.as_view(), name='annual_purchase_record_edit'),
    path('annual-purchase-records/<int:pk>/delete/', views.AnnualPurchaseRecordDeleteView.as_view(), name='annual_purchase_record_delete'),
    
    # Annual Plant Purchase Item URLs
    path('annual-purchase-records/<int:purchase_record_id>/add-item/', views.AnnualPurchaseItemCreateView.as_view(), name='annual_purchase_item_create'),
    path('annual-purchase-records/<int:purchase_record_id>/edit-item/<int:item_id>/', views.AnnualPurchaseItemUpdateView.as_view(), name='annual_purchase_item_edit'),
    path('annual-purchase-records/<int:purchase_record_id>/delete-item/<int:item_id>/', views.AnnualPurchaseItemDeleteView.as_view(), name='annual_purchase_item_delete'),
    path('annual-purchase-records/<int:pk>/edit/', views.AnnualPurchaseRecordUpdateView.as_view(), name='annual_purchase_record_edit'),
    
    # Document Management URLs
    path('annual-purchase-records/<int:pk>/add-document/', views.DocumentCreateView.as_view(), name='document_create'),
    path('annual-purchase-records/<int:pk>/documents/', views.DocumentListView.as_view(), name='document_list'),
    path('documents/<int:pk>/edit/', views.DocumentUpdateView.as_view(), name='document_edit'),
    path('documents/<int:pk>/delete/', views.DocumentDeleteView.as_view(), name='document_delete'),
    path('documents/<int:pk>/', views.DocumentDetailView.as_view(), name='document_detail'),
    
    # Get Varieties By Plant URL
    path('get-varieties/', GetVarietiesByPlant.as_view(), name='get_varieties'),
    
    path('', include(router.urls)),
]