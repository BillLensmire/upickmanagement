from django.urls import path
from . import views

app_name = 'seedmgr'

urlpatterns = [
    # Seed Saving Record URLs
    path('', views.SeedSavingRecordListView.as_view(), name='list'),
    path('create/', views.SeedSavingRecordCreateView.as_view(), name='create'),
    path('<uuid:pk>/', views.SeedSavingRecordDetailView.as_view(), name='detail'),
    path('<uuid:pk>/edit/', views.SeedSavingRecordUpdateView.as_view(), name='edit'),
    path('<uuid:pk>/delete/', views.SeedSavingRecordDeleteView.as_view(), name='delete'),
    path('<uuid:pk>/duplicate/', views.duplicate_seed_record, name='duplicate'),
    
    # QR Code Label Generation
    path('<uuid:pk>/label/', views.generate_qr_label, name='qr_label'),
    path('labels/print/', views.print_multiple_labels, name='print_multiple_labels'),
    
    # Seed Image URLs
    path('<uuid:seed_record_pk>/images/add/', views.SeedImageCreateView.as_view(), name='add_image'),
    path('images/<int:pk>/delete/', views.SeedImageDeleteView.as_view(), name='delete_image'),
    
    # Viability Test URLs
    path('<uuid:seed_record_pk>/tests/add/', views.ViabilityTestCreateView.as_view(), name='add_test'),
    path('tests/<int:pk>/delete/', views.ViabilityTestDeleteView.as_view(), name='delete_test'),
]
