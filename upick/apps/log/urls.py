from django.urls import path
from . import views

app_name = 'log'

urlpatterns = [
    # Log Entry Parent URLs
    path('', views.LogEntryParentListView.as_view(), name='log_parent_list'),
    path('create/', views.LogEntryParentCreateView.as_view(), name='log_parent_create'),
    path('<int:pk>/', views.LogEntryParentDetailView.as_view(), name='log_parent_detail'),
    path('<int:pk>/update/', views.LogEntryParentUpdateView.as_view(), name='log_parent_update'),
    path('<int:pk>/delete/', views.LogEntryParentDeleteView.as_view(), name='log_parent_delete'),
    
    # Log Entry URLs
    path('<int:parent_id>/entry/create/', views.LogEntryCreateView.as_view(), name='log_entry_create'),
    path('entry/<int:pk>/update/', views.LogEntryUpdateView.as_view(), name='log_entry_update'),
    path('entry/<int:pk>/delete/', views.LogEntryDeleteView.as_view(), name='log_entry_delete'),
    
    # Log Entry Photo URLs
    path('entry/<int:log_entry_id>/photo/create/', views.LogEntryPhotoCreateView.as_view(), name='log_entry_photo_create'),
    path('photo/<int:pk>/update/', views.LogEntryPhotoUpdateView.as_view(), name='log_entry_photo_update'),
    path('photo/<int:pk>/delete/', views.LogEntryPhotoDeleteView.as_view(), name='log_entry_photo_delete'),
    
    # Log Entry File URLs
    path('entry/<int:log_entry_id>/file/create/', views.LogEntryFileCreateView.as_view(), name='log_entry_file_create'),
    path('file/<int:pk>/update/', views.LogEntryFileUpdateView.as_view(), name='log_entry_file_update'),
    path('file/<int:pk>/delete/', views.LogEntryFileDeleteView.as_view(), name='log_entry_file_delete'),

    # PDF Export
    path('<int:pk>/pdf/', views.LogEntryPDFView.as_view(), name='log_entries_pdf'),
]
