from django.db import models
from django.contrib.auth.models import User, Group
from django.utils import timezone
from apps.plants.models import Plant
from apps.cpoi.models import PlantType as CPOIPlantType, CriticalPointInfluence, GrowthPhase
from apps.perennialplants.models import PerennialPlant
import os
from apps.common.utils import get_photo_user_dir, get_file_user_dir, get_video_user_dir

def get_photo_upload_path(instance, filename):
    return get_photo_user_dir('research_photos',filename)

def get_file_upload_path(instance, filename):
    return get_file_user_dir('research_files',filename)

def get_video_upload_path(instance, filename):
    return get_video_user_dir('research_videos',filename)

def get_transcript_upload_path(instance, filename):
    return get_file_user_dir('research_transcripts', filename)


class ResearchTag(models.Model):
    """Tags for flexible categorization and search"""
    TAG_TYPE_CHOICES = [
        ('TOPIC', 'Topic'),
        ('TECHNIQUE', 'Technique'),
        ('MINERAL', 'Mineral/Nutrient'),
        ('PEST', 'Pest'),
        ('DISEASE', 'Disease'),
        ('SEASON', 'Season'),
        ('GROWTH_STAGE', 'Growth Stage'),
        ('SOIL', 'Soil'),
        ('FOLIAR', 'Foliar'),
        ('REGENERATIVE', 'Regenerative Practice'),
        ('ORGANIC', 'Organic Practice'),
        ('OTHER', 'Other'),
    ]
    
    name = models.CharField(
        max_length=100,
        unique=True
    )
    tag_type = models.CharField(
        max_length=20,
        choices=TAG_TYPE_CHOICES,
        default='TOPIC'
    )
    description = models.TextField(
        blank=True,
        null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} ({self.get_tag_type_display()})"
    
    class Meta:
        ordering = ['tag_type', 'name']
        verbose_name = "Research Tag"
        verbose_name_plural = "Research Tags"


class ResearchAuthor(models.Model):
    """Authors/Experts for research sources (e.g., John Kempf, Elaine Ingham)"""
    EXPERTISE_CHOICES = [
        ('REGENERATIVE', 'Regenerative Agriculture'),
        ('ORGANIC', 'Organic Farming'),
        ('SOIL_SCIENCE', 'Soil Science'),
        ('PLANT_NUTRITION', 'Plant Nutrition'),
        ('PEST_MANAGEMENT', 'Pest Management'),
        ('MARKET_GARDEN', 'Market Garden'),
        ('PERMACULTURE', 'Permaculture'),
        ('BIODYNAMIC', 'Biodynamic'),
        ('GENERAL', 'General Agriculture'),
        ('OTHER', 'Other'),
    ]
    
    name = models.CharField(
        max_length=255
    )
    organization = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Organization or company (e.g., Advancing Eco Agriculture)"
    )
    expertise = models.CharField(
        max_length=20,
        choices=EXPERTISE_CHOICES,
        default='GENERAL'
    )
    website = models.URLField(
        blank=True,
        null=True
    )
    bio = models.TextField(
        blank=True,
        null=True,
        help_text="Brief biography or background"
    )
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Personal notes about this author's work and relevance to your farm"
    )
    is_favorite = models.BooleanField(
        default=False,
        help_text="Mark as a favorite/frequently referenced author"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        if self.organization:
            return f"{self.name} ({self.organization})"
        return self.name
    
    class Meta:
        ordering = ['name']
        verbose_name = "Research Author"
        verbose_name_plural = "Research Authors"


# only needed for django makemigrations to work
def research_file_upload_path(instance, filename):
    return get_file_user_dir('research_files',filename)

# only needed for django makemigrations to work
def research_image_upload_path(instance, filename):
    return get_photo_user_dir('research_images',filename)

class ResearchCategory(models.Model):
    """Categories for organizing research content"""
    name = models.CharField(
        max_length=100
    )
    description = models.TextField(
        blank=True,
        null=True
    )
    parent = models.ForeignKey(
        'self', on_delete=models.CASCADE, null=True, blank=True, related_name='subcategories'
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        auto_now=True
    )
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = "Research Categories"
        ordering = ['name']


class ResearchSource(models.Model):
    """Source types for research information"""
    SOURCE_TYPES = [
        ('RESEARCH_PAPER', 'Research Paper'),
        ('AI_CHAT', 'AI Chat'),
        ('PODCAST', 'Podcast'),
        ('VIDEO', 'Video'),
        ('YOUTUBE', 'YouTube'),
        ('GROWER', 'Other Grower'),
        ('BOOK', 'Book'),
        ('WEBSITE', 'Website'),
        ('CONFERENCE', 'Conference'),
        ('WEBINAR', 'Webinar'),
        ('COURSE', 'Online Course'),
        ('EXPERIMENT', 'Personal Experiment'),
        ('FIELD_OBSERVATION', 'Field Observation'),
        ('OTHER', 'Other'),
    ]
    
    name = models.CharField(
        max_length=255
    )
    source_type = models.CharField(
        max_length=20,
        choices=SOURCE_TYPES
    )
    # Keep legacy author field for backward compatibility
    author = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Legacy author field - prefer using research_author link"
    )
    # Link to ResearchAuthor for structured author management
    research_author = models.ForeignKey(
        ResearchAuthor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sources',
        help_text="Link to a structured author record"
    )
    publication_date = models.DateField(
        blank=True,
        null=True
    )
    url = models.URLField(
        blank=True,
        null=True
    )
    description = models.TextField(
        blank=True,
        null=True
    )
    # For podcast/video sources - track if transcript exists
    has_transcript = models.BooleanField(
        default=False,
        help_text="Does this source have a Whisper transcript?"
    )
    duration_minutes = models.IntegerField(
        null=True,
        blank=True,
        help_text="Duration of audio/video in minutes"
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} ({self.get_source_type_display()})"
    
    def get_author_display(self):
        """Return author name from either research_author or legacy author field"""
        if self.research_author:
            return self.research_author.name
        return self.author or "Unknown"
    
    class Meta:
        ordering = ['-created_at']


class ResearchEntry(models.Model):
    """Main research entry - can be general or plant-specific"""
    APPLICABILITY_CHOICES = [
        ('GENERAL', 'General - Applies to All Plants'),
        ('CATEGORY', 'Category Specific'),
        ('PLANT_SPECIFIC', 'Plant Specific'),
        ('PERENNIAL', 'Perennial Specific'),
    ]
    
    title = models.CharField(
        max_length=255
    )
    content = models.TextField(
        help_text="Main research content, can include cut and paste text"
    )
    summary = models.TextField(
        blank=True,
        null=True,
        help_text="Brief summary of the research findings"
    )
    key_takeaways = models.TextField(
        blank=True,
        null=True,
        help_text="Key points or takeaways from the research"
    )
    practical_application = models.TextField(
        blank=True,
        null=True,
        help_text="How to apply this research on your farm"
    )
    categories = models.ManyToManyField(
        ResearchCategory,
        blank=True,
        related_name='research_entries'
    )
    # Tags for flexible categorization and search
    tags = models.ManyToManyField(
        ResearchTag,
        blank=True,
        related_name='research_entries'
    )
    parent = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='children'
    )
    source = models.ForeignKey(
        ResearchSource,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='research_entries'
    )
    related_entries = models.ManyToManyField(
        'self',
        blank=True,
        symmetrical=True
    )
    
    # Plant applicability
    applicability = models.CharField(
        max_length=20,
        choices=APPLICABILITY_CHOICES,
        default='GENERAL',
        help_text="Does this research apply to all plants or specific ones?"
    )
    # Link to specific annual plants
    plants = models.ManyToManyField(
        Plant,
        blank=True,
        related_name='research_entries',
        help_text="Specific annual plants this research applies to"
    )
    # Link to perennial plants
    perennial_plants = models.ManyToManyField(
        PerennialPlant,
        blank=True,
        related_name='research_entries',
        help_text="Specific perennial plants this research applies to"
    )
    # Link to CPOI plant types (categories like flowering/fruiting, root crops)
    cpoi_plant_types = models.ManyToManyField(
        CPOIPlantType,
        blank=True,
        related_name='research_entries',
        help_text="CPOI plant type categories this applies to"
    )
    # Link to specific CPOI stages
    cpoi_stages = models.ManyToManyField(
        CriticalPointInfluence,
        blank=True,
        related_name='research_entries',
        help_text="Specific CPOI stages this research is relevant to"
    )
    # Link to growth phases
    growth_phases = models.ManyToManyField(
        GrowthPhase,
        blank=True,
        related_name='research_entries',
        help_text="Growth phases this research applies to"
    )
    
    # Rating and priority
    importance = models.IntegerField(
        default=3,
        help_text="Importance rating 1-5 (5 being most important)"
    )
    is_verified = models.BooleanField(
        default=False,
        help_text="Has this been verified/tested on your farm?"
    )
    verification_notes = models.TextField(
        blank=True,
        null=True,
        help_text="Notes from testing/verifying this research"
    )
    
    # Metadata
    created_by = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='research_entries'
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        auto_now=True
    )
    
    def __str__(self):
        return self.title
    
    class Meta:
        verbose_name_plural = "Research Entries"
        ordering = ['-created_at']



class ResearchFile(models.Model):
    """Model to store files related to research entries"""
    research_entry = models.ForeignKey(
        ResearchEntry, on_delete=models.CASCADE, related_name='files'
    )
    file = models.FileField(
        upload_to=get_file_upload_path
    )
    title = models.CharField(
        max_length=255
    )
    description = models.TextField(
        blank=True,
        null=True
    )
    file_type = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.title
    
    def filename(self):
        return os.path.basename(self.file.name)
    
    class Meta:
        ordering = ['-uploaded_at']


class ResearchImage(models.Model):
    """Model to store images related to research entries"""
    research_entry = models.ForeignKey(
        ResearchEntry, on_delete=models.CASCADE, related_name='images'
    )
    image = models.ImageField(
        upload_to=get_photo_upload_path
    )
    title = models.CharField(
        max_length=255
    )
    description = models.TextField(
        blank=True,
        null=True
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.title
    
    def filename(self):
        return os.path.basename(self.image.name)
    
    class Meta:
        ordering = ['-uploaded_at']


class ResearchTranscript(models.Model):
    """Model to store Whisper transcripts from podcasts/videos"""
    TRANSCRIPT_STATUS_CHOICES = [
        ('RAW', 'Raw Transcript'),
        ('CLEANED', 'Cleaned/Edited'),
        ('SUMMARIZED', 'Summarized'),
        ('INDEXED', 'Indexed for Search'),
    ]
    
    source = models.ForeignKey(
        ResearchSource,
        on_delete=models.CASCADE,
        related_name='transcripts',
        help_text="The source this transcript belongs to"
    )
    research_entry = models.ForeignKey(
        ResearchEntry,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='transcripts',
        help_text="Link to a research entry created from this transcript"
    )
    title = models.CharField(
        max_length=255,
        help_text="Title of the transcript"
    )
    # Raw transcript file from Whisper
    transcript_file = models.FileField(
        upload_to=get_transcript_upload_path,
        null=True,
        blank=True,
        help_text="Original transcript file (txt, srt, vtt)"
    )
    # Full transcript text for search
    transcript_text = models.TextField(
        help_text="Full transcript text content"
    )
    # Cleaned/processed version
    cleaned_text = models.TextField(
        blank=True,
        null=True,
        help_text="Cleaned/edited version of transcript"
    )
    # AI-generated summary
    ai_summary = models.TextField(
        blank=True,
        null=True,
        help_text="AI-generated summary of the transcript"
    )
    # Key topics extracted
    key_topics = models.TextField(
        blank=True,
        null=True,
        help_text="Key topics/themes identified in the transcript"
    )
    # Timestamps for important sections
    timestamps = models.JSONField(
        default=dict,
        blank=True,
        help_text="Important timestamps and their descriptions"
    )
    status = models.CharField(
        max_length=20,
        choices=TRANSCRIPT_STATUS_CHOICES,
        default='RAW'
    )
    # Processing metadata
    whisper_model = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Whisper model used (e.g., large-v2, medium)"
    )
    processing_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When the transcript was processed"
    )
    word_count = models.IntegerField(
        null=True,
        blank=True,
        help_text="Word count of transcript"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.title} - {self.get_status_display()}"
    
    def save(self, *args, **kwargs):
        # Auto-calculate word count
        if self.transcript_text:
            self.word_count = len(self.transcript_text.split())
        super().save(*args, **kwargs)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Research Transcript"
        verbose_name_plural = "Research Transcripts"


class ResearchKnowledgeSynthesis(models.Model):
    """Model for synthesizing knowledge from multiple research entries into actionable insights"""
    SYNTHESIS_TYPE_CHOICES = [
        ('PLANT_GUIDE', 'Plant Growing Guide'),
        ('TECHNIQUE', 'Technique Summary'),
        ('MINERAL_GUIDE', 'Mineral/Nutrient Guide'),
        ('PEST_MANAGEMENT', 'Pest Management Strategy'),
        ('DISEASE_MANAGEMENT', 'Disease Management Strategy'),
        ('SEASONAL_GUIDE', 'Seasonal Guide'),
        ('CPOI_SUMMARY', 'CPOI Stage Summary'),
        ('BEST_PRACTICES', 'Best Practices'),
        ('OTHER', 'Other'),
    ]
    
    title = models.CharField(
        max_length=255
    )
    synthesis_type = models.CharField(
        max_length=20,
        choices=SYNTHESIS_TYPE_CHOICES,
        default='BEST_PRACTICES'
    )
    description = models.TextField(
        help_text="Description of what this synthesis covers"
    )
    synthesized_content = models.TextField(
        help_text="The synthesized knowledge/recommendations"
    )
    action_items = models.TextField(
        blank=True,
        null=True,
        help_text="Specific action items derived from this synthesis"
    )
    # Link to source research entries
    source_entries = models.ManyToManyField(
        ResearchEntry,
        related_name='syntheses',
        help_text="Research entries used to create this synthesis"
    )
    # Link to plants
    plants = models.ManyToManyField(
        Plant,
        blank=True,
        related_name='knowledge_syntheses'
    )
    perennial_plants = models.ManyToManyField(
        PerennialPlant,
        blank=True,
        related_name='knowledge_syntheses'
    )
    # Link to CPOI
    cpoi_stages = models.ManyToManyField(
        CriticalPointInfluence,
        blank=True,
        related_name='knowledge_syntheses'
    )
    tags = models.ManyToManyField(
        ResearchTag,
        blank=True,
        related_name='knowledge_syntheses'
    )
    # Metadata
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='knowledge_syntheses'
    )
    is_published = models.BooleanField(
        default=False,
        help_text="Is this synthesis ready for use?"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.title} ({self.get_synthesis_type_display()})"
    
    class Meta:
        ordering = ['-updated_at']
        verbose_name = "Knowledge Synthesis"
        verbose_name_plural = "Knowledge Syntheses"
