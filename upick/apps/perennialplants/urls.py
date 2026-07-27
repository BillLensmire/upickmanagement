from django.urls import path
from . import views
from .views import (
    PerennialPlantListView, PerennialPlantDetailView, PerennialPlantCreateView, 
    PerennialPlantUpdateView, PerennialPlantDeleteView,
    PurchaseRecordCreateView,
    PurchaseRecordDetailView, PurchaseRecordUpdateView, PurchaseRecordDeleteView,
    DocumentCreateView, DocumentUpdateView, DocumentDeleteView, 
    ApplicationListDetailView, ApplicationListCreateView,
    ApplicationListUpdateView, ApplicationListDeleteView, YearTaskCreateView,
    YearTaskUpdateView, YearTaskDeleteView
)
# Financial cost management imports removed

app_name = 'perennialplants'

urlpatterns = [
    # Perennial Plant URLs
    path('', views.PerennialPlantListView.as_view(), name='list'),
    path('add/', views.PerennialPlantCreateView.as_view(), name='create'),
    path('<int:pk>/', views.PerennialPlantDetailView.as_view(), name='detail'),
    path('<int:pk>/edit/', views.PerennialPlantUpdateView.as_view(), name='edit'),
    path('<int:pk>/duplicate/', views.PerennialPlantDuplicateView.as_view(), name='duplicate'),
    path('search/', views.PerennialPlantSearchView.as_view(), name='search'),
    path('<int:pk>/delete/', views.PerennialPlantDeleteView.as_view(), name='delete'),
    
    # Purchase Record URLs
    path('purchase-records/', views.PurchaseRecordListView.as_view(), name='purchase_record_list'),
    path('purchase-records/add/', views.PurchaseRecordCreateView.as_view(), name='purchase_record_create'),
    path('purchase-records/<int:pk>/', views.PurchaseRecordDetailView.as_view(), name='purchase_record_detail'),
    path('purchase-records/<int:pk>/edit/', views.PurchaseRecordUpdateView.as_view(), name='purchase_record_edit'),
    path('purchase-records/<int:pk>/delete/', views.PurchaseRecordDeleteView.as_view(), name='purchase_record_delete'),
    path('purchase-records/<int:purchase_record_id>/add-item/', views.PurchaseItemCreateView.as_view(), name='purchase_item_create'),
    path('purchase-records/<int:purchase_record_id>/edit-item/<int:item_id>/', views.PurchaseItemUpdateView.as_view(), name='purchase_item_edit'),
    path('purchase-records/<int:purchase_record_id>/delete-item/<int:item_id>/', views.PurchaseItemDeleteView.as_view(), name='purchase_item_delete'),
    
    # Application List URLs
    path('application-lists/', views.ApplicationListView.as_view(), name='application_list'),
    path('application-lists/add/', views.ApplicationListCreateView.as_view(), name='application_list_create'),
    path('application-lists/<int:pk>/', views.ApplicationListDetailView.as_view(), name='application_list_detail'),
    path('application-lists/<int:pk>/edit/', views.ApplicationListUpdateView.as_view(), name='application_list_edit'),
    path('application-lists/<int:pk>/delete/', views.ApplicationListDeleteView.as_view(), name='application_list_delete'),
    
    # Year Task URLs
    path('application-lists/<int:application_list_id>/add-task/', views.YearTaskCreateView.as_view(), name='year_task_create'),
    path('application-lists/<int:application_list_id>/edit-task/<int:task_id>/', views.YearTaskUpdateView.as_view(), name='year_task_edit'),
    path('application-lists/<int:application_list_id>/delete-task/<int:task_id>/', views.YearTaskDeleteView.as_view(), name='year_task_delete'),
    
    # Document URLs
    path('purchase-records/<int:purchase_record_id>/add-document/', DocumentCreateView.as_view(), name='purchase_document_create'),
    path('purchase-records/<int:purchase_record_id>/edit-document/<int:document_id>/', DocumentUpdateView.as_view(), name='purchase_document_edit'),
    path('purchase-records/<int:purchase_record_id>/delete-document/<int:document_id>/', DocumentDeleteView.as_view(), name='purchase_document_delete'),
    
    # Financial Analysis URLs removed
]
