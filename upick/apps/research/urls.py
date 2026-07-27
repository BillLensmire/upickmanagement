from django.urls import path
from . import views

app_name = 'research'

urlpatterns = [
    # PDF Search & Attach
    path('entries/<int:entry_id>/pdf-search/', views.PDFSearchAttachView.as_view(), name='entry_pdf_search'),
    path('pdf-preview/', views.PDFPreviewView.as_view(), name='pdf_preview'),
    # Dashboard
    path('', views.ResearchDashboardView.as_view(), name='dashboard'),
    
    # Help Guide
    path('help/', views.ResearchHelpGuideView.as_view(), name='help_guide'),
    
    # Category URLs
    path('categories/', views.ResearchCategoryListView.as_view(), name='category_list'),
    path('categories/add/', views.ResearchCategoryCreateView.as_view(), name='category_create'),
    path('categories/<int:pk>/', views.ResearchCategoryDetailView.as_view(), name='category_detail'),
    path('categories/<int:pk>/edit/', views.ResearchCategoryUpdateView.as_view(), name='category_edit'),
    path('categories/<int:pk>/delete/', views.ResearchCategoryDeleteView.as_view(), name='category_delete'),
    
    # Source URLs
    path('sources/', views.ResearchSourceListView.as_view(), name='source_list'),
    path('sources/add/', views.ResearchSourceCreateView.as_view(), name='source_create'),
    path('sources/<int:pk>/', views.ResearchSourceDetailView.as_view(), name='source_detail'),
    path('sources/<int:pk>/edit/', views.ResearchSourceUpdateView.as_view(), name='source_edit'),
    path('sources/<int:pk>/delete/', views.ResearchSourceDeleteView.as_view(), name='source_delete'),
    
    # Entry URLs
    path('entries/', views.ResearchEntryListView.as_view(), name='entry_list'),
    path('entries/add/', views.ResearchEntryCreateView.as_view(), name='entry_create'),
    path('entries/<int:pk>/', views.ResearchEntryDetailView.as_view(), name='entry_detail'),
    path('entries/<int:pk>/edit/', views.ResearchEntryUpdateView.as_view(), name='entry_edit'),
    path('entries/<int:pk>/delete/', views.ResearchEntryDeleteView.as_view(), name='entry_delete'),
    path('entries/search/', views.ResearchEntrySearchView.as_view(), name='entry_search'),
    
    # File URLs
    path('entries/<int:entry_id>/files/add/', views.ResearchFileCreateView.as_view(), name='file_create'),
    path('files/<int:pk>/delete/', views.ResearchFileDeleteView.as_view(), name='file_delete'),
    path('files/<int:pk>/edit/', views.ResearchFileUpdateView.as_view(), name='file_edit'),
    
    # Image URLs
    path('entries/<int:entry_id>/images/add/', views.ResearchImageCreateView.as_view(), name='image_create'),
    path('images/<int:pk>/delete/', views.ResearchImageDeleteView.as_view(), name='image_delete'),
    path('images/<int:pk>/edit/', views.ResearchImageUpdateView.as_view(), name='image_edit'),
    
    # Tag URLs
    path('tags/', views.ResearchTagListView.as_view(), name='tag_list'),
    path('tags/add/', views.ResearchTagCreateView.as_view(), name='tag_create'),
    path('tags/<int:pk>/edit/', views.ResearchTagUpdateView.as_view(), name='tag_edit'),
    path('tags/<int:pk>/delete/', views.ResearchTagDeleteView.as_view(), name='tag_delete'),
    
    # Author URLs
    path('authors/', views.ResearchAuthorListView.as_view(), name='author_list'),
    path('authors/add/', views.ResearchAuthorCreateView.as_view(), name='author_create'),
    path('authors/<int:pk>/', views.ResearchAuthorDetailView.as_view(), name='author_detail'),
    path('authors/<int:pk>/edit/', views.ResearchAuthorUpdateView.as_view(), name='author_edit'),
    path('authors/<int:pk>/delete/', views.ResearchAuthorDeleteView.as_view(), name='author_delete'),
    
    # Transcript URLs
    path('transcripts/', views.ResearchTranscriptListView.as_view(), name='transcript_list'),
    path('transcripts/add/', views.ResearchTranscriptCreateView.as_view(), name='transcript_create'),
    path('transcripts/<int:pk>/', views.ResearchTranscriptDetailView.as_view(), name='transcript_detail'),
    path('transcripts/<int:pk>/edit/', views.ResearchTranscriptUpdateView.as_view(), name='transcript_edit'),
    path('transcripts/<int:pk>/delete/', views.ResearchTranscriptDeleteView.as_view(), name='transcript_delete'),
    
    # Knowledge Synthesis URLs
    path('synthesis/', views.ResearchKnowledgeSynthesisListView.as_view(), name='synthesis_list'),
    path('synthesis/add/', views.ResearchKnowledgeSynthesisCreateView.as_view(), name='synthesis_create'),
    path('synthesis/<int:pk>/', views.ResearchKnowledgeSynthesisDetailView.as_view(), name='synthesis_detail'),
    path('synthesis/<int:pk>/edit/', views.ResearchKnowledgeSynthesisUpdateView.as_view(), name='synthesis_edit'),
    path('synthesis/<int:pk>/delete/', views.ResearchKnowledgeSynthesisDeleteView.as_view(), name='synthesis_delete'),
]
