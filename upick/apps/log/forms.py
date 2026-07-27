from django import forms
from .models import LogEntryParent, LogEntry, LogEntryPhoto, LogEntryFile
from apps.common.image_utils import resize_image

class LogEntryParentForm(forms.ModelForm):
    class Meta:
        model = LogEntryParent
        fields = ['entry_type', 'title']
        widgets = {
            'entry_type': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        
        # Sort entry_type choices alphabetically while maintaining Bootstrap 5 styling
        self.fields['entry_type'].choices = sorted(
            self.fields['entry_type'].choices,
            key=lambda x: x[1]
        )
        self.fields['entry_type'].widget.attrs.update({'class': 'form-select'})
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.group:
            instance.group = self.group
        if commit:
            instance.save()
        return instance


class LogEntryForm(forms.ModelForm):
    class Meta:
        model = LogEntry
        fields = ['log_date', 'notes', 'notes_includes_latex']
        widgets = {
            'log_date': forms.DateInput(format='%m/%d/%Y', attrs={'class': 'form-control datepicker', 'autocomplete': 'off', 'placeholder': 'mm/dd/yyyy'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'notes_includes_latex': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def __init__(self, *args, **kwargs):
        kwargs.pop('group', None)
        kwargs.pop('log_entry_parent', None)
        super().__init__(*args, **kwargs)
        
        # Make all fields optional for better UX
        for field in self.fields:
            self.fields[field].required = False


class LogEntryPhotoForm(forms.ModelForm):
    class Meta:
        model = LogEntryPhoto
        fields = ['photo', 'caption']
        widgets = {
            'photo': forms.FileInput(attrs={'class': 'form-control'}),
            'caption': forms.TextInput(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.log_entry = kwargs.pop('log_entry', None)
        super().__init__(*args, **kwargs)
    
    def clean_photo(self):
        """Resize the image if it's larger than the configured dimensions"""
        photo = self.cleaned_data.get('photo')
        if photo:
            # Only resize if this is a new upload (not an existing file)
            if hasattr(photo, 'content_type'):
                photo = resize_image(photo)
        return photo
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.log_entry:
            instance.log_entry = self.log_entry
        if commit:
            instance.save()
        return instance


class LogEntryFileForm(forms.ModelForm):
    class Meta:
        model = LogEntryFile
        fields = ['file', 'caption']
        widgets = {
            'file': forms.FileInput(attrs={'class': 'form-control'}),
            'caption': forms.TextInput(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.log_entry = kwargs.pop('log_entry', None)
        super().__init__(*args, **kwargs)
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.log_entry:
            instance.log_entry = self.log_entry
        if commit:
            instance.save()
        return instance
