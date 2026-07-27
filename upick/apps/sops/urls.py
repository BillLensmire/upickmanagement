from django.urls import path
from . import views

app_name = 'sops'

urlpatterns = [
    # SGOP URLs
    path('sgops/', views.SGOPListView.as_view(), name='sgop_list'),
    path('sgops/add/', views.SGOPCreateView.as_view(), name='sgop_create'),
    path('sgops/<int:pk>/', views.SGOPDetailView.as_view(), name='sgop_detail'),
    path('sgops/<int:pk>/edit/', views.SGOPUpdateView.as_view(), name='sgop_edit'),
    path('sgops/<int:pk>/delete/', views.SGOPDeleteView.as_view(), name='sgop_delete'),
    
    # SGOP Phase URLs
    path('sgops/<int:sgop_id>/phases/add/', views.SGOPPhaseCreateView.as_view(), name='phase_create'),
    path('phases/<int:pk>/edit/', views.SGOPPhaseUpdateView.as_view(), name='phase_edit'),
    path('phases/<int:pk>/delete/', views.SGOPPhaseDeleteView.as_view(), name='phase_delete'),
    
    # SGOP Step URLs
    path('phases/<int:phase_id>/steps/add/', views.SGOPStepCreateView.as_view(), name='step_create'),
    path('steps/<int:pk>/edit/', views.SGOPStepUpdateView.as_view(), name='step_edit'),
    path('steps/<int:pk>/delete/', views.SGOPStepDeleteView.as_view(), name='step_delete'),
]
