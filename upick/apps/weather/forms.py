from django import forms
from django.utils.translation import gettext_lazy as _
from apps.planning.models import GardenConfiguration
from .models import GDUTracker


class WeatherLocationForm(forms.ModelForm):
    class Meta:
        model = GardenConfiguration
        fields = [
            'city', 'state', 'zip_code',
            'latitude', 'longitude',
            'weather_alerts_enabled', 'weather_email_enabled',
        ]
        widgets = {
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Lawrence'}),
            'state': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., KS', 'maxlength': '2'}),
            'zip_code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 66044'}),
            'latitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001', 'placeholder': 'e.g., 38.9717'}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001', 'placeholder': 'e.g., -95.2353'}),
            'weather_alerts_enabled': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'weather_email_enabled': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        lat = cleaned_data.get('latitude')
        lon = cleaned_data.get('longitude')
        if not lat or not lon:
            raise forms.ValidationError(
                _('Latitude and longitude are required for weather data.')
            )
        return cleaned_data


class GDUTrackerForm(forms.ModelForm):
    class Meta:
        model = GDUTracker
        fields = [
            'name', 'plant', 'variety', 'planting_schedule',
            'planting_date', 'base_temp_f', 'target_gdu', 'notes',
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Field A Sweet Corn'}),
            'plant': forms.Select(attrs={'class': 'form-select'}),
            'variety': forms.Select(attrs={'class': 'form-select'}),
            'planting_schedule': forms.Select(attrs={'class': 'form-select'}),
            'planting_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'base_temp_f': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'target_gdu': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': 'e.g., 2700 for corn'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        if group:
            from apps.plants.models import Plant, Variety
            from apps.schedule.models import PlantingSchedule
            self.fields['plant'].queryset = Plant.objects.filter(group=group)
            self.fields['variety'].queryset = Variety.objects.filter(group=group)
            self.fields['planting_schedule'].queryset = PlantingSchedule.objects.filter(group=group)
        self.fields['plant'].required = False
        self.fields['variety'].required = False
        self.fields['planting_schedule'].required = False
        self.fields['target_gdu'].required = False
        self.fields['notes'].required = False
