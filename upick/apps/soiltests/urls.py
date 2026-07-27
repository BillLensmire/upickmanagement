from django.urls import path
from . import views

app_name = 'soiltests'

urlpatterns = [
    # SoilTest urls
    path('', views.SoilTestListView.as_view(), name='soil_test_list'),
    path('create/', views.SoilTestCreateView.as_view(), name='soil_test_create'),
    path('<int:pk>/', views.SoilTestDetailView.as_view(), name='soil_test_detail'),
    path('<int:pk>/update/', views.SoilTestUpdateView.as_view(), name='soil_test_update'),
    path('<int:pk>/delete/', views.SoilTestDeleteView.as_view(), name='soil_test_delete'),
    
    # AmmendmentRecommendations urls
    path('<int:soil_test_id>/recommendations/', views.AmmendmentRecommendationsListView.as_view(), name='ammendment_recommendations_list'),
    path('<int:soil_test_id>/recommendations/create/', views.AmmendmentRecommendationsCreateView.as_view(), name='ammendment_recommendations_create'),
    path('recommendations/<int:pk>/', views.AmmendmentRecommendationsDetailView.as_view(), name='ammendment_recommendations_detail'),
    path('recommendations/<int:pk>/update/', views.AmmendmentRecommendationsUpdateView.as_view(), name='ammendment_recommendations_update'),
    path('recommendations/<int:pk>/delete/', views.AmmendmentRecommendationsDeleteView.as_view(), name='ammendment_recommendations_delete'),
    
    # AmmendmentItem urls
    path('recommendations/<int:recommendation_id>/items/', views.AmmendmentItemListView.as_view(), name='ammendment_item_list'),
    path('recommendations/<int:recommendation_id>/items/create/', views.AmmendmentItemCreateView.as_view(), name='ammendment_item_create'),
    path('items/<int:pk>/update/', views.AmmendmentItemUpdateView.as_view(), name='ammendment_item_update'),
    path('items/<int:pk>/delete/', views.AmmendmentItemDeleteView.as_view(), name='ammendment_item_delete'),
]
