from django import forms
from .models import SoilTest, AmmendmentRecommendations, AmmendmentItem
from django.contrib.auth.models import Group
from apps.planning.models import Supplier

class SoilTestForm(forms.ModelForm):
    class Meta:
        model = SoilTest
        fields = [
            'sample_date', 'description', 'lab_name', 'lab_url', 'sample_location', 
            'report_from_lab', 'report_from_analysis'
        ]
        widgets = {
            'sample_date': forms.DateInput(attrs={'class': 'form-control datepicker', 'placeholder': 'MM/DD/YYYY'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'lab_name': forms.TextInput(attrs={'class': 'form-control'}),
            'lab_url': forms.URLInput(attrs={'class': 'form-control'}),
            'sample_location': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        super(SoilTestForm, self).__init__(*args, **kwargs)


class AmmendmentRecommendationsForm(forms.ModelForm):
    class Meta:
        model = AmmendmentRecommendations
        fields = [
            'name', 'notes', 'foliar_drench_recipe', 'bed_width', 'bed_length', 'number_of_beds', 'square_feet_from_analysis'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'foliar_drench_recipe': forms.Select(attrs={'class': 'form-control'}),
            'bed_width': forms.NumberInput(attrs={'class': 'form-control'}),
            'bed_length': forms.NumberInput(attrs={'class': 'form-control'}),
            'number_of_beds': forms.NumberInput(attrs={'class': 'form-control'}),
            'square_feet_from_analysis': forms.NumberInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        self.soil_test = kwargs.pop('soil_test', None)
        super(AmmendmentRecommendationsForm, self).__init__(*args, **kwargs)


class AmmendmentItemForm(forms.ModelForm):
    class Meta:
        model = AmmendmentItem
        fields = [
            'name', 'notes', 'source_of_amendment', 'quantity', 'unit'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'source_of_amendment': forms.TextInput(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'unit': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        self.ammendment_recommendation = kwargs.pop('ammendment_recommendation', None)
        super(AmmendmentItemForm, self).__init__(*args, **kwargs)
