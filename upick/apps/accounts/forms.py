from django import forms
from .models import CustomWorkClient, CustomWorkLog, CustomWorkLogPhoto


class CustomWorkClientForm(forms.ModelForm):
    class Meta:
        model = CustomWorkClient
        fields = [
            'name', 'street_address', 'city', 'state_province', 'postal_code', 'country',
            'phone', 'email',
            'work_type', 'work_description',
            'planned_start_date', 'planned_end_date',
            'notes', 'is_active'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'street_address': forms.TextInput(attrs={'class': 'form-control'}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'state_province': forms.TextInput(attrs={'class': 'form-control'}),
            'postal_code': forms.TextInput(attrs={'class': 'form-control'}),
            'country': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'work_type': forms.Select(attrs={'class': 'form-select'}),
            'work_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'planned_start_date': forms.DateInput(
                format='%m/%d/%Y',
                attrs={'class': 'form-control datepicker', 'autocomplete': 'off', 'placeholder': 'mm/dd/yyyy'}
            ),
            'planned_end_date': forms.DateInput(
                format='%m/%d/%Y',
                attrs={'class': 'form-control datepicker', 'autocomplete': 'off', 'placeholder': 'mm/dd/yyyy'}
            ),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        
        # Sort work_type choices alphabetically
        self.fields['work_type'].choices = sorted(
            self.fields['work_type'].choices,
            key=lambda x: x[1]
        )
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.group:
            instance.group = self.group
        if commit:
            instance.save()
        return instance


class CustomWorkLogForm(forms.ModelForm):
    class Meta:
        model = CustomWorkLog
        fields = [
            'client', 'work_date', 'hours_worked',
            'work_performed', 'materials_used',
            'cost', 'notes'
        ]
        widgets = {
            'client': forms.Select(attrs={'class': 'form-select'}),
            'work_date': forms.DateInput(
                format='%m/%d/%Y',
                attrs={'class': 'form-control datepicker', 'autocomplete': 'off', 'placeholder': 'mm/dd/yyyy'}
            ),
            'hours_worked': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.25'}),
            'work_performed': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'materials_used': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        self.client = kwargs.pop('client', None)
        super().__init__(*args, **kwargs)
        
        # Filter clients by group
        if self.group:
            self.fields['client'].queryset = CustomWorkClient.objects.filter(
                group=self.group
            ).order_by('name')
        
        # If client is provided, set it as initial and hide the field
        if self.client:
            self.fields['client'].initial = self.client
            self.fields['client'].widget = forms.HiddenInput()
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.group:
            instance.group = self.group
        if self.client:
            instance.client = self.client
        if commit:
            instance.save()
        return instance


class CustomWorkLogPhotoForm(forms.ModelForm):
    class Meta:
        model = CustomWorkLogPhoto
        fields = ['photo', 'caption']
        widgets = {
            'photo': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'caption': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Optional caption'}),
        }
