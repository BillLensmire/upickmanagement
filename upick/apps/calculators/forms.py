from django import forms
from django.utils.translation import gettext_lazy as _
from .models import BoronSource, CoverCropSeed, CoverCropSeedPurchase, CoverCropRecipe, CoverCropRecipeItem, PlantFamily
from apps.planning.models import Supplier


class BoronSourceForm(forms.ModelForm):
    class Meta:
        model = BoronSource
        fields = ['name', 'boron_percentage', 'description', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'boron_percentage': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class BoronCalculatorForm(forms.Form):
    bed_width = forms.DecimalField(
        label=_('Bed Width (feet)'),
        max_digits=10,
        decimal_places=2,
        min_value=0.01,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': 'Enter width in feet'
        }),
        help_text=_('Width of the bed in feet')
    )
    
    bed_length = forms.DecimalField(
        label=_('Bed Length (feet)'),
        max_digits=10,
        decimal_places=2,
        min_value=0.01,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': 'Enter length in feet'
        }),
        help_text=_('Length of the bed in feet')
    )
    
    boron_source = forms.ModelChoiceField(
        label=_('Boron Source'),
        queryset=BoronSource.objects.none(),
        widget=forms.Select(attrs={
            'class': 'form-select'
        }),
        help_text=_('Select the boron source material')
    )
    
    target_boron_rate = forms.DecimalField(
        label=_('Target Elemental Boron (lbs/acre)'),
        max_digits=10,
        decimal_places=2,
        min_value=0.01,
        required=False,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': 'Enter target rate or overridecalculate from rainfall'
        }),
        help_text=_('Target elemental boron application rate in pounds per acre')
    )
    
    annual_rainfall = forms.DecimalField(
        label=_('Annual Rainfall (inches)'),
        max_digits=10,
        decimal_places=2,
        min_value=0.01,
        required=False,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': 'Enter annual rainfall'
        }),
        help_text=_('Annual rainfall in inches (calculate target of: 0.5 lbs boron per acre per 10" rain)')
    )
    
    def __init__(self, *args, **kwargs):
        group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        if group:
            self.fields['boron_source'].queryset = BoronSource.objects.filter(group=group, is_active=True)
    
    def clean(self):
        cleaned_data = super().clean()
        target_boron_rate = cleaned_data.get('target_boron_rate')
        annual_rainfall = cleaned_data.get('annual_rainfall')
        
        if not target_boron_rate and not annual_rainfall:
            raise forms.ValidationError(
                _('Please enter either a target boron rate or annual rainfall amount.')
            )
        
        return cleaned_data


class SoilBoronCalculatorForm(forms.Form):
    bed_width = forms.DecimalField(
        label=_('Bed Width (feet)'),
        max_digits=10,
        decimal_places=2,
        min_value=0.01,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': 'Enter width in feet'
        }),
        help_text=_('Width of the bed in feet')
    )
    
    bed_length = forms.DecimalField(
        label=_('Bed Length (feet)'),
        max_digits=10,
        decimal_places=2,
        min_value=0.01,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': 'Enter length in feet'
        }),
        help_text=_('Length of the bed in feet')
    )
    
    current_boron_ppm = forms.DecimalField(
        label=_('Current Boron (PPM)'),
        max_digits=10,
        decimal_places=2,
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': 'Enter current boron level'
        }),
        help_text=_('Current boron level from soil test in parts per million')
    )
    
    calcium_lbs_acre = forms.DecimalField(
        label=_('Calcium (lbs/acre)'),
        max_digits=10,
        decimal_places=2,
        min_value=0.01,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': 'Enter calcium in lbs/acre'
        }),
        help_text=_('Calcium level from soil test in pounds per acre')
    )
    
    target_boron_ppm = forms.DecimalField(
        label=_('Target Boron (PPM)'),
        max_digits=10,
        decimal_places=2,
        min_value=0.01,
        initial=3.0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': 'Enter target boron PPM',
            'value': '3.0'
        }),
        help_text=_('Target boron level in PPM (default: 3 PPM per 1000 PPM Ca)')
    )
    
    boron_source = forms.ModelChoiceField(
        label=_('Boron Source'),
        queryset=BoronSource.objects.none(),
        widget=forms.Select(attrs={
            'class': 'form-select'
        }),
        help_text=_('Select the boron source material')
    )
    
    def __init__(self, *args, **kwargs):
        group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        if group:
            self.fields['boron_source'].queryset = BoronSource.objects.filter(group=group, is_active=True)


class CoverCropSeedForm(forms.ModelForm):
    class Meta:
        model = CoverCropSeed
        fields = ['name', 'plant_family', 'plant_species', 'description', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'plant_family': forms.Select(attrs={'class': 'form-select'}),
            'plant_species': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Raphanus sativus'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        if group:
            self.fields['plant_family'].queryset = PlantFamily.objects.filter(group=group, is_active=True).order_by('name')
            self.fields['plant_family'].empty_label = '-- Select Plant Family --'


class PlantFamilyForm(forms.ModelForm):
    class Meta:
        model = PlantFamily
        fields = ['name', 'common_name', 'description', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Brassicaceae'}),
            'common_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Mustard family'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)

    def clean_name(self):
        name = self.cleaned_data.get('name')
        if name and self.group:
            queryset = PlantFamily.objects.filter(group=self.group, name__iexact=name)
            if self.instance and self.instance.pk:
                queryset = queryset.exclude(pk=self.instance.pk)
            if queryset.exists():
                raise forms.ValidationError(_('A plant family with this name already exists in your group.'))
        return name


class CoverCropSeedPurchaseForm(forms.ModelForm):
    class Meta:
        model = CoverCropSeedPurchase
        fields = ['supplier', 'purchase_date', 'bag_size_lbs', 'price_per_bag', 'quantity', 'lot_number', 'notes']
        widgets = {
            'supplier': forms.Select(attrs={'class': 'form-select'}),
            'purchase_date': forms.DateInput(attrs={'class': 'form-control datepicker', 'type': 'text'}),
            'bag_size_lbs': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'price_per_bag': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'lot_number': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        if group:
            self.fields['supplier'].queryset = Supplier.objects.filter(group=group).order_by('name')


class CoverCropRecipeForm(forms.ModelForm):
    class Meta:
        model = CoverCropRecipe
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class CoverCropRecipeItemForm(forms.ModelForm):
    class Meta:
        model = CoverCropRecipeItem
        fields = ['seed', 'rate_oz_per_acre']
        widgets = {
            'seed': forms.Select(attrs={'class': 'form-select'}),
            'rate_oz_per_acre': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
        }

    def __init__(self, *args, **kwargs):
        group = kwargs.pop('group', None)
        recipe = kwargs.pop('recipe', None)
        super().__init__(*args, **kwargs)
        if group:
            self.fields['seed'].queryset = CoverCropSeed.objects.filter(group=group, is_active=True)
        if recipe:
            existing_seeds = recipe.items.values_list('seed_id', flat=True)
            if self.instance.pk:
                existing_seeds = existing_seeds.exclude(pk=self.instance.seed_id)
            self.fields['seed'].queryset = self.fields['seed'].queryset.exclude(pk__in=existing_seeds)


class CoverCropCalculatorForm(forms.Form):
    recipe = forms.ModelChoiceField(
        label=_('Cover Crop Recipe'),
        queryset=CoverCropRecipe.objects.none(),
        widget=forms.Select(attrs={'class': 'form-select'}),
        help_text=_('Select the cover crop mix recipe')
    )

    bed_width = forms.DecimalField(
        label=_('Bed Width (inches)'),
        max_digits=10,
        decimal_places=2,
        min_value=0.01,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': 'Enter width in inches'
        }),
        help_text=_('Width of each bed in inches')
    )

    bed_length = forms.DecimalField(
        label=_('Bed Length (feet)'),
        max_digits=10,
        decimal_places=2,
        min_value=0.01,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': 'Enter length in feet'
        }),
        help_text=_('Length of each bed in feet')
    )

    number_of_beds = forms.IntegerField(
        label=_('Number of Beds'),
        min_value=1,
        initial=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': '1'
        }),
        help_text=_('How many beds of this size')
    )

    def __init__(self, *args, **kwargs):
        group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        if group:
            self.fields['recipe'].queryset = CoverCropRecipe.objects.filter(group=group)
