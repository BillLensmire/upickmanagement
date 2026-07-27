from django import forms
from django.forms import inlineformset_factory, BaseInlineFormSet
from django.utils.translation import gettext_lazy as _
from decimal import Decimal
from .models import Material, ChelationRatio, ChelationCalculation, ChelationCalculationLigand, FoliarRecommendation, CalculationInstruction, MaterialPurchase


class MaterialForm(forms.ModelForm):
    class Meta:
        model = Material
        fields = ['name', 'material_type', 'molecular_weight', 'element_symbol', 'element_percentage', 'elemental_atomic_weight', 'description', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'material_type': forms.Select(attrs={'class': 'form-select'}),
            'molecular_weight': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.0001'}),
            'element_symbol': forms.TextInput(attrs={'class': 'form-control'}),
            'element_percentage': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'elemental_atomic_weight': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.0001'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        material_type = cleaned_data.get('material_type')
        element_symbol = cleaned_data.get('element_symbol')
        element_percentage = cleaned_data.get('element_percentage')
        
        if material_type == 'mineral':
            if element_symbol and element_percentage:
                if element_percentage < 0 or element_percentage > 100:
                    raise forms.ValidationError(_('Element percentage must be between 0 and 100'))
        
        return cleaned_data


class FoliarRecommendationForm(forms.ModelForm):
    class Meta:
        model = FoliarRecommendation
        fields = ['mineral', 'element_symbol', 'min_ppm', 'max_ppm', 'notes', 'is_active']
        widgets = {
            'mineral': forms.Select(attrs={'class': 'form-select'}),
            'element_symbol': forms.TextInput(attrs={'class': 'form-control'}),
            'min_ppm': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'max_ppm': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def __init__(self, *args, **kwargs):
        group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        
        if group:
            self.fields['mineral'].queryset = Material.objects.filter(group=group, material_type='mineral', is_active=True)
    
    def clean(self):
        cleaned_data = super().clean()
        min_ppm = cleaned_data.get('min_ppm')
        max_ppm = cleaned_data.get('max_ppm')
        
        if min_ppm and max_ppm:
            if min_ppm >= max_ppm:
                raise forms.ValidationError(_('Minimum PPM must be less than maximum PPM'))
        
        return cleaned_data


class ChelationRatioForm(forms.ModelForm):
    class Meta:
        model = ChelationRatio
        fields = ['mineral', 'chelator', 'molar_ratio', 'weight_ratio_override', 'notes', 'is_recommended']
        widgets = {
            'mineral': forms.Select(attrs={'class': 'form-select'}),
            'chelator': forms.Select(attrs={'class': 'form-select'}),
            'molar_ratio': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'weight_ratio_override': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'is_recommended': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def __init__(self, *args, **kwargs):
        group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        
        if group:
            self.fields['mineral'].queryset = Material.objects.filter(group=group, material_type='mineral', is_active=True)
            self.fields['chelator'].queryset = Material.objects.filter(group=group, material_type='chelator', is_active=True)


class LigandForm(forms.Form):
    chelator = forms.ModelChoiceField(
        queryset=Material.objects.none(),
        widget=forms.Select(attrs={'class': 'form-select ligand-chelator'}),
        label=_('Chelator')
    )
    molar_ratio = forms.DecimalField(
        max_digits=5,
        decimal_places=2,
        widget=forms.NumberInput(attrs={'class': 'form-control ligand-ratio', 'step': '0.01', 'readonly': 'readonly'}),
        label=_('Molar Ratio'),
        initial=1.00
    )
    percentage = forms.DecimalField(
        max_digits=5,
        decimal_places=2,
        min_value=Decimal('0.01'),
        max_value=Decimal('100.00'),
        widget=forms.NumberInput(attrs={'class': 'form-control ligand-percentage', 'step': '0.01'}),
        label=_('Percentage'),
        initial=100.00
    )
    
    def __init__(self, *args, **kwargs):
        group = kwargs.pop('group', None)
        mineral = kwargs.pop('mineral', None)
        super().__init__(*args, **kwargs)
        
        if group:
            self.fields['chelator'].queryset = Material.objects.filter(
                group=group,
                material_type='chelator',
                is_active=True
            )


class BaseLigandFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        
        if any(self.errors):
            return
        
        total_percentage = Decimal('0')
        chelators = []
        
        for form in self.forms:
            if self.can_delete and self._should_delete_form(form):
                continue
            
            if form.cleaned_data:
                percentage = form.cleaned_data.get('percentage')
                chelator = form.cleaned_data.get('chelator')
                
                if percentage:
                    total_percentage += percentage
                
                if chelator:
                    if chelator in chelators:
                        raise forms.ValidationError(_('Each chelator can only be used once.'))
                    chelators.append(chelator)
        
        if total_percentage != Decimal('100.00'):
            raise forms.ValidationError(
                _('Total percentage must equal 100%. Current total: %(total)s%%') % {'total': total_percentage}
            )


class ChelationCalculatorForm(forms.Form):
    batch_size_gallons = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal('0.01'),
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': 'Enter batch size'
        }),
        label=_('Batch Size (gallons)'),
        help_text=_('Total volume of solution to make')
    )
    
    mineral = forms.ModelChoiceField(
        queryset=Material.objects.none(),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label=_('Mineral'),
        help_text=_('Select the mineral to chelate')
    )
    
    mineral_amount_grams = forms.DecimalField(
        max_digits=10,
        decimal_places=4,
        min_value=Decimal('0.0001'),
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.0001',
            'placeholder': 'Enter amount'
        }),
        label=_('Mineral Amount (grams)'),
        help_text=_('Amount of mineral or mineral salt')
    )
    
    mineral_is_salt = forms.BooleanField(
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label=_('Using mineral salt'),
        help_text=_('Check if using a mineral salt compound')
    )
    
    calculation_name = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Optional name for this calculation'
        }),
        label=_('Calculation Name (optional)')
    )
    
    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        
        if self.group:
            self.fields['mineral'].queryset = Material.objects.filter(
                group=self.group,
                material_type='mineral',
                is_active=True
            )


class CalculationInstructionForm(forms.ModelForm):
    class Meta:
        model = CalculationInstruction
        fields = ['instruction_type', 'material', 'title', 'content', 'order', 'is_active']
        widgets = {
            'instruction_type': forms.Select(attrs={'class': 'form-select'}),
            'material': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 6}),
            'order': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def __init__(self, *args, **kwargs):
        group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        
        if group:
            self.fields['material'].queryset = Material.objects.filter(group=group, is_active=True)
        
        self.fields['material'].required = False
    
    def clean(self):
        cleaned_data = super().clean()
        instruction_type = cleaned_data.get('instruction_type')
        material = cleaned_data.get('material')
        
        if instruction_type in ['mineral', 'chelator'] and not material:
            raise forms.ValidationError(_('Material is required for mineral and chelator instructions'))
        
        if instruction_type == 'global' and material:
            raise forms.ValidationError(_('Material should be blank for global instructions'))
        
        if instruction_type == 'mineral' and material and material.material_type != 'mineral':
            raise forms.ValidationError(_('Selected material must be a mineral'))
        
        if instruction_type == 'chelator' and material and material.material_type != 'chelator':
            raise forms.ValidationError(_('Selected material must be a chelator'))
        
        return cleaned_data


class MaterialPurchaseForm(forms.ModelForm):
    class Meta:
        model = MaterialPurchase
        fields = ['material', 'purchase_date', 'quantity_grams', 'total_cost', 'supplier', 'notes']
        widgets = {
            'material': forms.Select(attrs={'class': 'form-select'}),
            'purchase_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'quantity_grams': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'id': 'id_quantity_grams'}),
            'total_cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'id': 'id_total_cost'}),
            'supplier': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        
        if group:
            self.fields['material'].queryset = Material.objects.filter(group=group, is_active=True)
    
    def clean_quantity_grams(self):
        quantity = self.cleaned_data.get('quantity_grams')
        if quantity and quantity <= 0:
            raise forms.ValidationError(_('Quantity must be greater than zero'))
        return quantity
    
    def clean_total_cost(self):
        cost = self.cleaned_data.get('total_cost')
        if cost and cost <= 0:
            raise forms.ValidationError(_('Total cost must be greater than zero'))
        return cost
