from __future__ import annotations

from django import forms
from django.forms.widgets import ClearableFileInput, Textarea
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column

from .models import DailyNote


class DailyNoteForm(forms.ModelForm):
    class Meta:
        model = DailyNote
        fields = ["notes", "is_gratitude", "gratitude_theme"]
        widgets = {
            "notes": Textarea(attrs={"rows": 5, "placeholder": "Notes for the day..."}),
            "gratitude_theme": forms.TextInput(attrs={"placeholder": "e.g. Harvest blessing, New job, Good health"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = "post"
        # This form is rendered inside a <form> tag in the template, so prevent
        # crispy from outputting its own <form> tag to avoid nested forms.
        self.helper.form_tag = False
        self.helper.layout = Layout(
            Row(Column("notes")),
            Row(Column("is_gratitude"), Column("gratitude_theme")),
        )


class MultiFileClearableInput(ClearableFileInput):
    allow_multiple_selected = True


class MediaUploadForm(forms.Form):
    files = forms.FileField(
        widget=MultiFileClearableInput(attrs={
            "multiple": True,
            "accept": "image/*,video/*",
            "capture": "environment",
            "class": "form-control",
        }),
        required=True,
        label="Photos/Videos",
    )
    caption = forms.CharField(
        max_length=255,
        required=False,
        widget=forms.TextInput(attrs={"placeholder": "Optional caption applied to all uploads"}),
        label="Caption (optional)",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.enctype = "multipart/form-data"
        # This form is rendered inside a <form> tag in the template, so prevent
        # crispy from outputting its own <form> tag to avoid nested forms.
        self.helper.form_tag = False
        self.helper.layout = Layout(
            Row(Column("files")),
            Row(Column("caption")),
        )
