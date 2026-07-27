from django import forms
from django.utils import timezone
from .models import (
    ResearchCategory, ResearchSource, ResearchEntry, ResearchFile, ResearchImage,
    ResearchTag, ResearchAuthor, ResearchTranscript, ResearchKnowledgeSynthesis
)
from apps.common.image_utils import resize_image
from apps.plants.models import Plant
from apps.perennialplants.models import PerennialPlant
from apps.cpoi.models import PlantType as CPOIPlantType, CriticalPointInfluence, GrowthPhase

class DateInput(forms.DateInput):
    input_type = 'date'
    format = '%m/%d/%Y'

class ResearchCategoryForm(forms.ModelForm):
    class Meta:
        model = ResearchCategory
        fields = ['name', 'description', 'parent']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Exclude self from parent choices to prevent circular references
        if self.instance.pk:
            self.fields['parent'].queryset = ResearchCategory.objects.exclude(pk=self.instance.pk)
        
        # Add Bootstrap classes
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'


class ResearchSourceForm(forms.ModelForm):
    class Meta:
        model = ResearchSource
        fields = [
            'name', 'source_type', 'research_author', 'author', 
            'publication_date', 'url', 'description',
            'has_transcript', 'duration_minutes'
        ]
        widgets = {
            'publication_date': DateInput(),
            'description': forms.Textarea(attrs={'rows': 4}),
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add Bootstrap classes
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
            if field_name == 'publication_date':
                field.widget.attrs['data-provide'] = 'datepicker'
                field.widget.attrs['data-date-format'] = 'mm/dd/yyyy'
            if field_name == 'has_transcript':
                field.widget.attrs['class'] = 'form-check-input'


class ResearchEntryForm(forms.ModelForm):
    class Meta:
        model = ResearchEntry
        fields = [
            'title', 'content', 'summary', 'key_takeaways', 'practical_application',
            'categories', 'tags', 'source', 'related_entries', 'parent',
            'applicability', 'plants', 'perennial_plants',
            'cpoi_plant_types', 'cpoi_stages', 'growth_phases',
            'importance', 'is_verified', 'verification_notes'
        ]
        widgets = {
            'content': forms.Textarea(attrs={'rows': 10}),
            'summary': forms.Textarea(attrs={'rows': 4}),
            'key_takeaways': forms.Textarea(attrs={'rows': 4}),
            'practical_application': forms.Textarea(attrs={'rows': 4}),
            'verification_notes': forms.Textarea(attrs={'rows': 3}),
            'parent': forms.Select(attrs={'class': 'form-select'}),
            'importance': forms.Select(choices=[(i, str(i)) for i in range(1, 6)]),
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add Bootstrap classes
        for field_name, field in self.fields.items():
            if field_name == 'is_verified':
                field.widget.attrs['class'] = 'form-check-input'
            elif field_name in ['parent', 'importance']:
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = 'form-control'
            if field_name in ['categories', 'related_entries', 'tags', 'plants', 
                             'perennial_plants', 'cpoi_plant_types', 'cpoi_stages', 
                             'growth_phases']:
                field.widget.attrs['class'] += ' select2'
        
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        
        if commit:
            instance.save()            
            # Save many-to-many fields
            self.save_m2m()
        
        return instance


class ResearchFileForm(forms.ModelForm):
    class Meta:
        model = ResearchFile
        fields = ['file', 'title', 'description', 'file_type']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }
        
    def __init__(self, *args, entry_id=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.entry_id = entry_id
        # Add Bootstrap classes
        for field_name, field in self.fields.items():
            if field_name != 'file':
                field.widget.attrs['class'] = 'form-control'


class ResearchImageForm(forms.ModelForm):
    class Meta:
        model = ResearchImage
        fields = ['image', 'title', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }
        
    def __init__(self, *args, entry_id=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.entry_id = entry_id
        # Add Bootstrap classes
        for field_name, field in self.fields.items():
            if field_name != 'image':
                field.widget.attrs['class'] = 'form-control'
    
    def clean_image(self):
        """Resize the image if it's larger than the configured dimensions"""
        image = self.cleaned_data.get('image')
        if image:
            # Only resize if this is a new upload (not an existing file)
            if hasattr(image, 'content_type'):
                image = resize_image(image)
        return image


class ResearchTagForm(forms.ModelForm):
    class Meta:
        model = ResearchTag
        fields = ['name', 'tag_type', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'


class ResearchAuthorForm(forms.ModelForm):
    class Meta:
        model = ResearchAuthor
        fields = ['name', 'organization', 'expertise', 'website', 'bio', 'notes', 'is_favorite']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4}),
            'notes': forms.Textarea(attrs={'rows': 4}),
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name == 'is_favorite':
                field.widget.attrs['class'] = 'form-check-input'
            else:
                field.widget.attrs['class'] = 'form-control'


class ResearchTranscriptForm(forms.ModelForm):
    class Meta:
        model = ResearchTranscript
        fields = [
            'source', 'research_entry', 'title', 'transcript_file', 
            'transcript_text', 'cleaned_text', 'ai_summary', 'key_topics',
            'status', 'whisper_model', 'processing_date'
        ]
        widgets = {
            'transcript_text': forms.Textarea(attrs={'rows': 10}),
            'cleaned_text': forms.Textarea(attrs={'rows': 10}),
            'ai_summary': forms.Textarea(attrs={'rows': 6}),
            'key_topics': forms.Textarea(attrs={'rows': 4}),
            'processing_date': DateInput(),
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name != 'transcript_file':
                field.widget.attrs['class'] = 'form-control'


class ResearchKnowledgeSynthesisForm(forms.ModelForm):
    class Meta:
        model = ResearchKnowledgeSynthesis
        fields = [
            'title', 'synthesis_type', 'description', 'synthesized_content',
            'action_items', 'source_entries', 'plants', 'perennial_plants',
            'cpoi_stages', 'tags', 'is_published'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'synthesized_content': forms.Textarea(attrs={'rows': 10}),
            'action_items': forms.Textarea(attrs={'rows': 6}),
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name == 'is_published':
                field.widget.attrs['class'] = 'form-check-input'
            else:
                field.widget.attrs['class'] = 'form-control'
            if field_name in ['source_entries', 'plants', 'perennial_plants', 
                             'cpoi_stages', 'tags']:
                field.widget.attrs['class'] += ' select2'
