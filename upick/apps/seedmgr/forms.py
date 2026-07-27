from django import forms
from django.contrib.auth.models import User
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column, Div, HTML, Field
from crispy_forms.bootstrap import FormActions
from .models import SeedSavingRecord, SeedImage, ViabilityTest
from apps.plants.models import Variety
from apps.common.image_utils import resize_image


class SeedSavingRecordForm(forms.ModelForm):
    """Form for creating and editing seed saving records"""
    
    class Meta:
        model = SeedSavingRecord
        fields = [
            'variety', 'variety_name_override', 'scientific_name', 'seed_type',
            'pollination_type', 'harvest_year', 'harvest_date', 'harvest_location',
            'seed_source', 'parent_generation', 'generation_number',
            'plant_performance_notes', 'selection_criteria', 'fruit_history',
            'processing_method', 'processing_date', 'storage_method',
            'storage_location', 'storage_condition', 'estimated_seed_count',
            'weight_grams', 'isolation_method', 'potential_crosses',
            'general_notes'
        ]
        widgets = {
            'harvest_date': forms.DateInput(attrs={'type': 'date'}),
            'processing_date': forms.DateInput(attrs={'type': 'date'}),
            'seed_source': forms.Textarea(attrs={'rows': 3}),
            'plant_performance_notes': forms.Textarea(attrs={'rows': 3}),
            'selection_criteria': forms.Textarea(attrs={'rows': 3}),
            'fruit_history': forms.Textarea(attrs={'rows': 3}),
            'processing_method': forms.Textarea(attrs={'rows': 3}),
            'storage_method': forms.Textarea(attrs={'rows': 3}),
            'isolation_method': forms.Textarea(attrs={'rows': 3}),
            'potential_crosses': forms.Textarea(attrs={'rows': 3}),
            'general_notes': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        self.group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        
        # Store the current variety if this is an existing record
        current_variety = None
        instance_variety_id = getattr(self.instance, 'variety_id', None)
        if self.instance and instance_variety_id:
            try:
                current_variety = self.instance.variety
            except SeedSavingRecord.variety.RelatedObjectDoesNotExist:
                current_variety = None
        
        # Filter varieties to show only those with plants and plan_to_save_seed=True
        # Sort by plant name first, then variety name
        variety_queryset = Variety.objects.select_related('variety_plant').filter(
            variety_plan_to_save_seed=True
        ).order_by('variety_plant__name', 'variety_name')
        
        # If editing an existing record, make sure its variety is included even if it doesn't match the filter
        if current_variety and not variety_queryset.filter(pk=current_variety.pk).exists():
            variety_queryset = variety_queryset | Variety.objects.filter(pk=current_variety.pk)
        
        self.fields['variety'].queryset = variety_queryset
        
        # Override the __str__ method of the queryset to prefix variety name with plant name
        self.fields['variety'].label_from_instance = lambda obj: f"{obj.variety_plant.name} - {obj.variety_name}"
        
        # Filter parent generation to only show records from the same group
        if self.group:
            parent_queryset = SeedSavingRecord.objects.filter(
                group=self.group
            ).order_by('-harvest_year', 'variety__variety_name')
            
            # Exclude the current record from parent options to prevent circular references
            if self.instance and self.instance.pk:
                parent_queryset = parent_queryset.exclude(pk=self.instance.pk)
                
            self.fields['parent_generation'].queryset = parent_queryset
        
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            HTML('<h4 class="mb-3">Basic Information</h4>'),
            Row(
                Column('variety', css_class='form-group col-md-6 mb-3'),
                Column('variety_name_override', css_class='form-group col-md-6 mb-3'),
                Column('general_notes', css_class='form-group col-md-12 mb-3'),
                css_class='form-row'
            ),
            Row(
                Column('scientific_name', css_class='form-group col-md-6 mb-3'),
                Column('seed_type', css_class='form-group col-md-3 mb-3'),
                Column('pollination_type', css_class='form-group col-md-3 mb-3'),
                css_class='form-row'
            ),
            
            HTML('<h4 class="mb-3 mt-4">Harvest Details</h4>'),
            Row(
                Column('harvest_year', css_class='form-group col-md-3 mb-3'),
                Column('harvest_date', css_class='form-group col-md-3 mb-3'),
                Column('harvest_location', css_class='form-group col-md-6 mb-3'),
                css_class='form-row'
            ),
            
            HTML('<h4 class="mb-3 mt-4">Source & Lineage</h4>'),
            Field('seed_source', css_class='mb-3'),
            Row(
                Column('parent_generation', css_class='form-group col-md-8 mb-3'),
                Column('generation_number', css_class='form-group col-md-4 mb-3'),
                css_class='form-row'
            ),
            
            HTML('<h4 class="mb-3 mt-4">Plant Performance & Selection</h4>'),
            Field('plant_performance_notes', css_class='mb-3'),
            Field('selection_criteria', css_class='mb-3'),
            Field('fruit_history', css_class='mb-3'),
            
            HTML('<h4 class="mb-3 mt-4">Processing & Storage</h4>'),
            Row(
                Column('processing_method', css_class='form-group col-md-6 mb-3'),
                Column('processing_date', css_class='form-group col-md-6 mb-3'),
                css_class='form-row'
            ),
            Row(
                Column('storage_method', css_class='form-group col-md-6 mb-3'),
                Column('storage_location', css_class='form-group col-md-6 mb-3'),
                css_class='form-row'
            ),
            Row(
                Column('storage_condition', css_class='form-group col-md-4 mb-3'),
                Column('estimated_seed_count', css_class='form-group col-md-4 mb-3'),
                Column('weight_grams', css_class='form-group col-md-4 mb-3'),
                css_class='form-row'
            ),
            
            HTML('<h4 class="mb-3 mt-4">Cross-Pollination & Notes</h4>'),
            Field('isolation_method', css_class='mb-3'),
            Field('potential_crosses', css_class='mb-3'),
            
            FormActions(
                Submit('save', 'Save Seed Record', css_class='btn btn-primary'),
                HTML('<a href="{% url "seedmgr:list" %}" class="btn btn-secondary ms-2">Cancel</a>')
            )
        )

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.user and not instance.created_by_id:
            instance.created_by = self.user
        if self.group and not instance.group_id:
            instance.group = self.group
        if commit:
            instance.save()
        return instance


class SeedImageForm(forms.ModelForm):
    """Form for uploading images related to seed saving records"""
    
    class Meta:
        model = SeedImage
        fields = ['image', 'image_type', 'caption', 'taken_date']
        widgets = {
            'taken_date': forms.DateInput(attrs={'type': 'date'}),
            'caption': forms.TextInput(attrs={'placeholder': 'Brief description of the image'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_enctype = 'multipart/form-data'
        self.helper.layout = Layout(
            Row(
                Column('image', css_class='form-group col-md-12 mb-3'),
                css_class='form-row'
            ),
            Row(
                Column('image_type', css_class='form-group col-md-6 mb-3'),
                Column('taken_date', css_class='form-group col-md-6 mb-3'),
                css_class='form-row'
            ),
            Field('caption', css_class='mb-3'),
            FormActions(
                Submit('save', 'Upload Image', css_class='btn btn-primary'),
                HTML('<button type="button" class="btn btn-secondary ms-2" data-bs-dismiss="modal">Cancel</button>')
            )
        )
    
    def clean_image(self):
        """Resize the image if it's larger than the configured dimensions"""
        image = self.cleaned_data.get('image')
        if image:
            # Only resize if this is a new upload (not an existing file)
            if hasattr(image, 'content_type'):
                image = resize_image(image)
        return image


class ViabilityTestForm(forms.ModelForm):
    """Form for recording germination/viability tests"""
    
    class Meta:
        model = ViabilityTest
        fields = [
            'test_date', 'seeds_tested', 'seeds_germinated',
            'test_method', 'test_conditions', 'days_to_germination', 'notes'
        ]
        widgets = {
            'test_date': forms.DateInput(attrs={'type': 'date'}),
            'test_method': forms.Textarea(attrs={'rows': 2}),
            'test_conditions': forms.Textarea(attrs={'rows': 2}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            HTML('<h5 class="mb-3">Test Details</h5>'),
            Row(
                Column('test_date', css_class='form-group col-md-4 mb-3'),
                Column('seeds_tested', css_class='form-group col-md-4 mb-3'),
                Column('seeds_germinated', css_class='form-group col-md-4 mb-3'),
                css_class='form-row'
            ),
            Row(
                Column('days_to_germination', css_class='form-group col-md-12 mb-3'),
                css_class='form-row'
            ),
            HTML('<h5 class="mb-3">Test Conditions</h5>'),
            Field('test_method', css_class='mb-3'),
            Field('test_conditions', css_class='mb-3'),
            Field('notes', css_class='mb-3'),
            FormActions(
                Submit('save', 'Save Test Results', css_class='btn btn-success'),
                HTML('<button type="button" class="btn btn-secondary ms-2" data-bs-dismiss="modal">Cancel</button>')
            )
        )

    def clean(self):
        cleaned_data = super().clean()
        seeds_tested = cleaned_data.get('seeds_tested')
        seeds_germinated = cleaned_data.get('seeds_germinated')
        
        if seeds_tested and seeds_germinated:
            if seeds_germinated > seeds_tested:
                raise forms.ValidationError(
                    "Seeds germinated cannot be more than seeds tested."
                )
        
        return cleaned_data


class SeedSavingRecordFilterForm(forms.Form):
    """Form for filtering seed saving records"""
    
    YEAR_CHOICES = [(year, year) for year in range(2020, 2030)]
    
    variety = forms.ModelChoiceField(
        queryset=Variety.objects.select_related('variety_plant').all(),
        required=False,
        empty_label="All Varieties"
    )
    harvest_year = forms.ChoiceField(
        choices=[('', 'All Years')] + YEAR_CHOICES,
        required=False
    )
    seed_type = forms.ChoiceField(
        choices=[('', 'All Types')] + SeedSavingRecord.SEED_TYPE_CHOICES,
        required=False
    )
    viability_status = forms.ChoiceField(
        choices=[('', 'All Status')] + SeedSavingRecord.VIABILITY_STATUS_CHOICES,
        required=False
    )
    needs_testing = forms.BooleanField(
        required=False,
        label="Needs Viability Test"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'get'
        self.helper.form_class = 'form-inline'
        self.helper.layout = Layout(
            Row(
                Column('variety', css_class='form-group col-md-3 mb-2'),
                Column('harvest_year', css_class='form-group col-md-2 mb-2'),
                Column('seed_type', css_class='form-group col-md-2 mb-2'),
                Column('viability_status', css_class='form-group col-md-2 mb-2'),
                Column('needs_testing', css_class='form-group col-md-2 mb-2'),
                Column(
                    Submit('filter', 'Filter', css_class='btn btn-outline-primary btn-sm'),
                    css_class='form-group col-md-1 mb-2 d-flex align-items-end'
                ),
                css_class='form-row'
            )
        )
