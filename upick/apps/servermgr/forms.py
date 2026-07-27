from django import forms

class BlockIPsForm(forms.Form):
    """
    Form to edit the blockips.conf file.
    The entire file content is loaded into a textarea field.
    """
    content = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 20,
            'style': 'font-family: monospace;',
        }),
        required=True,
        help_text='Enter each IP address to block on a new line in the format "deny IP_ADDRESS;"'
    )
