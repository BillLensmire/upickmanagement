from django import forms
from django.forms import ModelForm
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column, HTML

from .models import (
    PlantCategory, PlantType, CriticalPointInfluence, 
    GrowthPhase, PlantHealthLevel, MineralInteraction, ApplicationMethod
)


class PlantCategoryForm(ModelForm):
    class Meta:
        model = PlantCategory
        fields = ['name', 'description', 'cpoi_notes']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'cpoi_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            'name',
            'description',
            'cpoi_notes',
            Row(
                Column(
                    Submit('submit', 'Save', css_class='btn btn-success'),
                    css_class='col-auto'
                ),
                Column(
                    HTML('<a href="{% url \'cpoi:category_list\' %}" class="btn btn-secondary">Cancel</a>'),
                    css_class='col-auto'
                ),
                css_class='mt-3'
            )
        )


class PlantTypeForm(ModelForm):
    class Meta:
        model = PlantType
        fields = ['name', 'category', 'description', 'is_annual', 'cpoi_notes']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'is_annual': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'cpoi_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('name', css_class='col-md-6'),
                Column('category', css_class='col-md-6'),
                css_class='form-row'
            ),
            'description',
            'is_annual',
            'cpoi_notes',
            Row(
                Column(
                    Submit('submit', 'Save', css_class='btn btn-success'),
                    css_class='col-auto'
                ),
                Column(
                    HTML('<a href="{% url \'cpoi:plant_type_list\' %}" class="btn btn-secondary">Cancel</a>'),
                    css_class='col-auto'
                ),
                css_class='mt-3'
            )
        )


class CriticalPointInfluenceForm(ModelForm):
    class Meta:
        model = CriticalPointInfluence
        fields = ['plant_type', 'name', 'timing_type', 'timing_days_low', 'timing_days_high', 
                  'timing_month_start', 'timing_month_end', 'timing_reference', 
                  'critical_minerals', 'purpose', 'notes', 'order']
        widgets = {
            'plant_type': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'timing_type': forms.Select(attrs={'class': 'form-select'}),
            'timing_days_low': forms.NumberInput(attrs={'class': 'form-control'}),
            'timing_days_high': forms.NumberInput(attrs={'class': 'form-control'}),
            'timing_month_start': forms.Select(attrs={'class': 'form-select'}),
            'timing_month_end': forms.Select(attrs={'class': 'form-select'}),
            'timing_reference': forms.TextInput(attrs={'class': 'form-control'}),
            'critical_minerals': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'purpose': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            HTML('<h4 class="mb-3">Basic Information</h4><hr>'),
            Row(
                Column('plant_type', css_class='col-md-6'),
                Column('name', css_class='col-md-6'),
                css_class='form-row'
            ),
            HTML('<h4 class="mt-4 mb-3">Timing Information</h4><hr>'),
            'timing_type',
            HTML('<h5 class="mt-3 mb-2">Day-Based Timing (for Annuals)</h5>'),
            Row(
                Column('timing_days_low', css_class='col-md-6'),
                Column('timing_days_high', css_class='col-md-6'),
                css_class='form-row'
            ),
            HTML('<h5 class="mt-3 mb-2">Calendar-Based Timing (for Perennials)</h5>'),
            Row(
                Column('timing_month_start', css_class='col-md-6'),
                Column('timing_month_end', css_class='col-md-6'),
                css_class='form-row'
            ),
            HTML('<h5 class="mt-3 mb-2">Timing Reference</h5>'),
            'timing_reference',
            HTML('<h4 class="mt-4 mb-3">Mineral & Purpose Details</h4><hr>'),
            'critical_minerals',
            'purpose',
            'notes',
            HTML('<h4 class="mt-4 mb-3">Organization</h4><hr>'),
            'order',
            Row(
                Column(
                    Submit('submit', 'Save', css_class='btn btn-success'),
                    css_class='col-auto'
                ),
                Column(
                    HTML('<a href="{% url \'cpoi:cpoi_list\' %}" class="btn btn-secondary">Cancel</a>'),
                    css_class='col-auto'
                ),
                css_class='mt-3'
            )
        )


class GrowthPhaseForm(ModelForm):
    class Meta:
        model = GrowthPhase
        fields = ['name', 'phase_type', 'description', 'key_minerals', 'group']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'phase_type': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'key_minerals': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'group': forms.Select(attrs={'class': 'form-select'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('name', css_class='col-md-6'),
                Column('phase_type', css_class='col-md-6'),
                css_class='form-row'
            ),
            'description',
            'key_minerals',
            'group',
            Row(
                Column(
                    Submit('submit', 'Save', css_class='btn btn-success'),
                    css_class='col-auto'
                ),
                Column(
                    HTML('<a href="{% url \'cpoi:growth_phase_list\' %}" class="btn btn-secondary">Cancel</a>'),
                    css_class='col-auto'
                ),
                css_class='mt-3'
            )
        )


class PlantHealthLevelForm(ModelForm):
    class Meta:
        model = PlantHealthLevel
        fields = ['level', 'name', 'description', 'mineral_requirements', 'resistance_benefits', 'group']
        widgets = {
            'level': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'mineral_requirements': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'resistance_benefits': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'group': forms.Select(attrs={'class': 'form-select'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('level', css_class='col-md-3'),
                Column('name', css_class='col-md-9'),
                css_class='form-row'
            ),
            'description',
            'mineral_requirements',
            'resistance_benefits',
            'group',
            Row(
                Column(
                    Submit('submit', 'Save', css_class='btn btn-success'),
                    css_class='col-auto'
                ),
                Column(
                    HTML('<a href="{% url \'cpoi:health_level_list\' %}" class="btn btn-secondary">Cancel</a>'),
                    css_class='col-auto'
                ),
                css_class='mt-3'
            )
        )


class MineralInteractionForm(ModelForm):
    class Meta:
        model = MineralInteraction
        fields = ['name', 'interaction_type', 'minerals_involved', 'description', 'timing_considerations', 'group']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'interaction_type': forms.Select(attrs={'class': 'form-select'}),
            'minerals_involved': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'timing_considerations': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'group': forms.Select(attrs={'class': 'form-select'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('name', css_class='col-md-6'),
                Column('interaction_type', css_class='col-md-6'),
                css_class='form-row'
            ),
            'minerals_involved',
            'description',
            'timing_considerations',
            'group',
            Row(
                Column(
                    Submit('submit', 'Save', css_class='btn btn-success'),
                    css_class='col-auto'
                ),
                Column(
                    HTML('<a href="{% url \'cpoi:interaction_list\' %}" class="btn btn-secondary">Cancel</a>'),
                    css_class='col-auto'
                ),
                css_class='mt-3'
            )
        )


class ApplicationMethodForm(ModelForm):
    class Meta:
        model = ApplicationMethod
        fields = ['name', 'method_type', 'description', 'timing_notes', 'application_rate', 'priority', 'group']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'method_type': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'timing_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'application_rate': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'priority': forms.NumberInput(attrs={'class': 'form-control'}),
            'group': forms.Select(attrs={'class': 'form-select'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('name', css_class='col-md-6'),
                Column('method_type', css_class='col-md-6'),
                css_class='form-row'
            ),
            'description',
            'timing_notes',
            'application_rate',
            Row(
                Column('priority', css_class='col-md-6'),
                Column('group', css_class='col-md-6'),
                css_class='form-row'
            ),
            Row(
                Column(
                    Submit('submit', 'Save', css_class='btn btn-success'),
                    css_class='col-auto'
                ),
                Column(
                    HTML('<a href="{% url \'cpoi:application_method_list\' %}" class="btn btn-secondary">Cancel</a>'),
                    css_class='col-auto'
                ),
                css_class='mt-3'
            )
        )
