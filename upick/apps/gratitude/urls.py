from django.urls import path

from . import views

app_name = 'gratitude'

urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),
    path('capture/', views.CaptureRedirectView.as_view(), name='quick_capture'),
    path('session/', views.WeeklySessionView.as_view(), name='weekly_session'),

    path('moments/', views.MomentListView.as_view(), name='moment_list'),
    path('moments/new/', views.MomentCreateView.as_view(), name='moment_create'),
    path('moments/<int:pk>/', views.MomentDetailView.as_view(), name='moment_detail'),
    path('moments/<int:pk>/edit/', views.MomentUpdateView.as_view(), name='moment_update'),
    path('moments/<int:pk>/delete/', views.MomentDeleteView.as_view(), name='moment_delete'),
    path('moments/photos/<int:pk>/delete/', views.MomentPhotoDeleteView.as_view(), name='moment_photo_delete'),

    path('ideas/', views.PostIdeaListView.as_view(), name='idea_list'),
    path('ideas/new/', views.PostIdeaCreateView.as_view(), name='idea_create'),
    path('ideas/<int:pk>/edit/', views.PostIdeaUpdateView.as_view(), name='idea_update'),
    path('ideas/<int:pk>/delete/', views.PostIdeaDeleteView.as_view(), name='idea_delete'),

    path('posts/', views.GratitudePostListView.as_view(), name='post_list'),
    path('posts/new/', views.GratitudePostCreateView.as_view(), name='post_create'),
    path('posts/<int:pk>/', views.GratitudePostDetailView.as_view(), name='post_detail'),
    path('posts/<int:pk>/edit/', views.GratitudePostUpdateView.as_view(), name='post_update'),
    path('posts/<int:pk>/delete/', views.GratitudePostDeleteView.as_view(), name='post_delete'),
    path('posts/<int:pk>/retry/', views.RetryPostView.as_view(), name='post_retry'),

    path('api/generate/', views.generate_post_ajax, name='generate_post'),

    path('categories/', views.CategoryListView.as_view(), name='category_list'),
    path('categories/new/', views.CategoryCreateView.as_view(), name='category_create'),
    path('categories/<int:pk>/edit/', views.CategoryUpdateView.as_view(), name='category_update'),
    path('categories/<int:pk>/delete/', views.CategoryDeleteView.as_view(), name='category_delete'),
    path('categories/<int:pk>/sub/new/', views.SubCategoryCreateView.as_view(), name='subcategory_create'),
    path('categories/<int:pk>/sub/<int:spk>/edit/', views.SubCategoryUpdateView.as_view(), name='subcategory_update'),
    path('categories/<int:pk>/sub/<int:spk>/delete/', views.SubCategoryDeleteView.as_view(), name='subcategory_delete'),
]
