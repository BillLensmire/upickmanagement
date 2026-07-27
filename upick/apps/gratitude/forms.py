from __future__ import annotations

from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Row, Column

from .models import GratitudeMoment, MomentCategory, MomentSubCategory, MomentPhoto, PostIdea, GratitudePost


class _MultiImageInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class GratitudeMomentForm(forms.ModelForm):
    photos = forms.FileField(
        widget=_MultiImageInput(attrs={
            'multiple': True,
            'accept': 'image/*',
            'class': 'form-control',
        }),
        required=False,
        label="Photos",
    )
    sub_categories = forms.ModelMultipleChoiceField(
        queryset=MomentSubCategory.objects.none(),
        widget=forms.CheckboxSelectMultiple(),
        required=False,
        label="Categories (optional)",
    )

    class Meta:
        model = GratitudeMoment
        fields = ['date', 'what_happened', 'why_thankful', 'bible_verse', 'sub_categories']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'what_happened': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Describe what happened...'}),
            'why_thankful': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Why are you thankful for this?'}),
            'bible_verse': forms.TextInput(attrs={'placeholder': 'e.g. Psalm 107:1'}),
        }
        labels = {
            'what_happened': 'What happened?',
            'why_thankful': 'Why am I thankful?',
            'bible_verse': 'Bible verse (optional)',
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            self.fields['sub_categories'].queryset = MomentSubCategory.objects.filter(
                category__user=user
            ).select_related('category').order_by('category__name', 'name')
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_tag = False
        self.helper.layout = Layout(
            Row(Column('date')),
            Row(Column('what_happened')),
            Row(Column('why_thankful')),
            Row(Column('bible_verse')),
            Row(Column('photos')),
        )


class MomentCategoryForm(forms.ModelForm):
    class Meta:
        model = MomentCategory
        fields = ['name']
        widgets = {'name': forms.TextInput(attrs={'placeholder': 'e.g. God\'s Provision'})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_tag = False


class MomentSubCategoryForm(forms.ModelForm):
    class Meta:
        model = MomentSubCategory
        fields = ['name']
        widgets = {'name': forms.TextInput(attrs={'placeholder': 'e.g. Rain'})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_tag = False


class PostIdeaForm(forms.ModelForm):
    class Meta:
        model = PostIdea
        fields = ['theme', 'scripture', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Additional notes for this post idea...'}),
            'scripture': forms.TextInput(attrs={'placeholder': 'e.g. Psalm 107:1'}),
            'theme': forms.TextInput(attrs={'placeholder': 'e.g. Harvest blessing, Healing, New opportunity'}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(Column('theme')),
            Row(Column('scripture')),
            Row(Column('notes')),
        )


class GratitudePostForm(forms.ModelForm):
    class Meta:
        model = GratitudePost
        fields = ['title', 'platforms', 'facebook_content', 'x_content', 'scheduled_at', 'attached_photos']
        widgets = {
            'facebook_content': forms.Textarea(attrs={'rows': 6, 'placeholder': 'Facebook post content...'}),
            'x_content': forms.Textarea(attrs={'rows': 3, 'placeholder': 'X (Twitter) post \u2014 280 characters max', 'maxlength': '280'}),
            'scheduled_at': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        }
        labels = {
            'attached_photos': 'Attach Photo(s)',
            'x_content': 'X (Twitter) Content',
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            self.fields['attached_photos'].queryset = MomentPhoto.objects.filter(
                moment__user=user
            ).select_related('moment').order_by('-moment__date')
        else:
            self.fields['attached_photos'].queryset = MomentPhoto.objects.none()
        self.fields['attached_photos'].required = False
        self.fields['scheduled_at'].required = False
        self.fields['facebook_content'].required = False
        self.fields['x_content'].required = False

        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(Column('title'), Column('platforms')),
            Row(Column('scheduled_at')),
            Row(Column('facebook_content')),
            Row(Column('x_content')),
            Row(Column('attached_photos')),
        )
