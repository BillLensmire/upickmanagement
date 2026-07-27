from django.contrib import admin
from .models import (
    ResearchCategory, ResearchSource, ResearchEntry, ResearchFile, ResearchImage,
    ResearchTag, ResearchAuthor, ResearchTranscript, ResearchKnowledgeSynthesis
)


@admin.register(ResearchTag)
class ResearchTagAdmin(admin.ModelAdmin):
    list_display = ['name', 'tag_type', 'created_at']
    list_filter = ['tag_type']
    search_fields = ['name', 'description']


@admin.register(ResearchAuthor)
class ResearchAuthorAdmin(admin.ModelAdmin):
    list_display = ['name', 'organization', 'expertise', 'is_favorite', 'created_at']
    list_filter = ['expertise', 'is_favorite']
    search_fields = ['name', 'organization', 'bio']


@admin.register(ResearchCategory)
class ResearchCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'parent', 'created_at']
    list_filter = ['parent']
    search_fields = ['name', 'description']


@admin.register(ResearchSource)
class ResearchSourceAdmin(admin.ModelAdmin):
    list_display = ['name', 'source_type', 'get_author_display', 'publication_date', 'has_transcript']
    list_filter = ['source_type', 'has_transcript', 'research_author']
    search_fields = ['name', 'author', 'description']
    date_hierarchy = 'publication_date'


@admin.register(ResearchEntry)
class ResearchEntryAdmin(admin.ModelAdmin):
    list_display = ['title', 'applicability', 'importance', 'is_verified', 'created_by', 'created_at']
    list_filter = ['applicability', 'importance', 'is_verified', 'categories', 'tags']
    search_fields = ['title', 'content', 'summary', 'key_takeaways']
    filter_horizontal = ['categories', 'tags', 'plants', 'perennial_plants', 
                        'cpoi_plant_types', 'cpoi_stages', 'growth_phases', 'related_entries']
    date_hierarchy = 'created_at'


@admin.register(ResearchFile)
class ResearchFileAdmin(admin.ModelAdmin):
    list_display = ['title', 'research_entry', 'file_type', 'uploaded_at']
    list_filter = ['file_type']
    search_fields = ['title', 'description']


@admin.register(ResearchImage)
class ResearchImageAdmin(admin.ModelAdmin):
    list_display = ['title', 'research_entry', 'uploaded_at']
    search_fields = ['title', 'description']


@admin.register(ResearchTranscript)
class ResearchTranscriptAdmin(admin.ModelAdmin):
    list_display = ['title', 'source', 'status', 'word_count', 'created_at']
    list_filter = ['status', 'whisper_model']
    search_fields = ['title', 'transcript_text', 'ai_summary', 'key_topics']
    date_hierarchy = 'created_at'


@admin.register(ResearchKnowledgeSynthesis)
class ResearchKnowledgeSynthesisAdmin(admin.ModelAdmin):
    list_display = ['title', 'synthesis_type', 'is_published', 'created_by', 'updated_at']
    list_filter = ['synthesis_type', 'is_published']
    search_fields = ['title', 'description', 'synthesized_content', 'action_items']
    filter_horizontal = ['source_entries', 'plants', 'perennial_plants', 'cpoi_stages', 'tags']
