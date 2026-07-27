from django import forms

class PDFSearchForm(forms.Form):
    folder = forms.CharField(label='Folder', max_length=512, required=True, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Enter folder path (absolute or relative to media root)'
    }))
    partial_filename = forms.CharField(label='Partial Filename', max_length=128, required=False, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Enter part of the filename (optional)'
    }))
