from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    # CustomWorkClient URLs
    path('clients/', views.CustomWorkClientListView.as_view(), name='client_list'),
    path('clients/add/', views.CustomWorkClientCreateView.as_view(), name='client_create'),
    path('clients/<int:pk>/', views.CustomWorkClientDetailView.as_view(), name='client_detail'),
    path('clients/<int:pk>/edit/', views.CustomWorkClientUpdateView.as_view(), name='client_edit'),
    path('clients/<int:pk>/delete/', views.CustomWorkClientDeleteView.as_view(), name='client_delete'),
    
    # CustomWorkLog URLs
    path('work-logs/', views.CustomWorkLogListView.as_view(), name='worklog_list'),
    path('work-logs/add/', views.CustomWorkLogCreateView.as_view(), name='worklog_create'),
    path('work-logs/<int:pk>/', views.CustomWorkLogDetailView.as_view(), name='worklog_detail'),
    path('work-logs/<int:pk>/edit/', views.CustomWorkLogUpdateView.as_view(), name='worklog_edit'),
    path('work-logs/<int:pk>/delete/', views.CustomWorkLogDeleteView.as_view(), name='worklog_delete'),
    
    # Work log creation from client detail page
    path('clients/<int:client_id>/add-work-log/', views.CustomWorkLogCreateView.as_view(), name='worklog_create_for_client'),
    
    # CustomWorkLogPhoto URLs
    path('work-logs/<int:worklog_id>/photos/add/', views.CustomWorkLogPhotoCreateView.as_view(), name='worklog_photo_create'),
    path('photos/<int:pk>/edit/', views.CustomWorkLogPhotoUpdateView.as_view(), name='worklog_photo_edit'),
    path('photos/<int:pk>/delete/', views.CustomWorkLogPhotoDeleteView.as_view(), name='worklog_photo_delete'),
]
