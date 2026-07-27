from django import forms
from django.utils.translation import gettext_lazy as _
from .models import FoliarDrenchProduct, FoliarDrenchCrop, FoliarDrenchRecipe, FoliarDrenchRecipeItem, FoliarDrenchInventory, FoliarDrenchSchedule, FoliarDrenchApplicator, WaterMode
from apps.planning.models import Supplier, SupplierCategory

class FoliarProductForm(forms.ModelForm):
    class Meta:
        model = FoliarDrenchProduct
        fields = [
            'retired', 'supplier', 'product_name', 'product_type', 'product_size', 'product_unit',
            'application_mode', 'price', 'url', 'description', 'application_rate_notes'
        ]
        widgets = {
            'retired': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'supplier': forms.Select(attrs={'class': 'form-select'}),
            'product_name': forms.TextInput(attrs={'class': 'form-control'}),
            'product_type': forms.Select(attrs={'class': 'form-select'}),
            'product_size': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'product_unit': forms.Select(attrs={'class': 'form-select'}),
            'application_mode': forms.Select(attrs={'class': 'form-select'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'url': forms.URLInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'application_rate_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        
        # Filter suppliers by the user's group
        if self.group:
            # Filter suppliers by the user's group and category FOLIAR_DRENCH
            self.fields['supplier'].queryset = Supplier.objects.filter(
                group=self.group,
                category__in=[SupplierCategory.FOLIAR_DRENCH, SupplierCategory.NOT_SPECIFIED]
            ).order_by('name')
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.group:
            instance.group = self.group
        if commit:
            instance.save()
        return instance


class FoliarDrenchCropForm(forms.ModelForm):
    class Meta:
        model = FoliarDrenchCrop
        fields = [
            'crop_name', 'description', 'row_feet', 'row_width', 'year'
        ]
        widgets = {
            'crop_name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'row_feet': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'row_width': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'year': forms.NumberInput(attrs={'class': 'form-control', 'step': '1'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
    
    def clean(self):
        cleaned_data = super().clean()
        group = self.group or self.instance.group
        crop_name = cleaned_data.get('crop_name')
        
        if group and crop_name:
            qs = FoliarDrenchCrop.objects.filter(group=group, crop_name__iexact=crop_name)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                self.add_error('crop_name', _('A foliar crop with this name already exists for this group.'))
        
        return cleaned_data
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.group:
            instance.group = self.group
        if commit:
            instance.save()
        return instance


class FoliarDrenchRecipeForm(forms.ModelForm):
    class Meta:
        model = FoliarDrenchRecipe
        fields = [
            'name', 'description', 'year'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'year': forms.NumberInput(attrs={'class': 'form-control', 'step': '1'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
    
    def get_errors(self):
        return self.errors
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.group:
            instance.group = self.group
        if commit:
            instance.save()
        return instance


class FoliarDrenchRecipeItemForm(forms.ModelForm):
    RATE_METHOD_CHOICES = [
        ('rate_per_acre', 'Rate per Acre'),
        ('ml_per_gallon', 'ml per Gallon of Water'),
    ]
    rate_method = forms.ChoiceField(
        choices=RATE_METHOD_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        initial='rate_per_acre',
        required=True,
        label='Rate Method',
    )

    class Meta:
        model = FoliarDrenchRecipeItem
        fields = [
            'foliar_drench_product', 'rate_per_acre', 'rate_unit', 'ml_per_gallon'
        ]
        widgets = {
            'foliar_drench_product': forms.Select(attrs={'class': 'form-select'}),
            'rate_per_acre': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'rate_unit': forms.Select(attrs={'class': 'form-select'}),
            'ml_per_gallon': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        self.recipe = kwargs.pop('recipe', None)
        super().__init__(*args, **kwargs)
        
        # Filter products by the user's group
        if self.group:
            self.fields['foliar_drench_product'].queryset = FoliarDrenchProduct.objects.filter(
                group=self.group
            ).order_by('product_name')
        
        # Set initial rate_method from existing instance
        if self.instance and self.instance.pk and self.instance.ml_per_gallon:
            self.initial['rate_method'] = 'ml_per_gallon'
        else:
            self.initial['rate_method'] = 'rate_per_acre'
        
        self.fields['rate_per_acre'].required = False
        self.fields['ml_per_gallon'].required = False

    def clean(self):
        cleaned_data = super().clean()
        rate_method = cleaned_data.get('rate_method')
        rate_per_acre = cleaned_data.get('rate_per_acre')
        ml_per_gallon = cleaned_data.get('ml_per_gallon')

        if rate_method == 'rate_per_acre':
            if not rate_per_acre:
                self.add_error('rate_per_acre', _('Please enter a rate per acre.'))
            cleaned_data['ml_per_gallon'] = None
        elif rate_method == 'ml_per_gallon':
            if not ml_per_gallon:
                self.add_error('ml_per_gallon', _('Please enter ml per gallon of water.'))
            cleaned_data['rate_per_acre'] = 0

        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.recipe:
            instance.foliar_drench_recipe = self.recipe
        if commit:
            instance.save()
        return instance


class FoliarDrenchInventoryForm(forms.ModelForm):
    class Meta:
        model = FoliarDrenchInventory
        fields = [
            'foliar_drench_product', 'quantity_on_hand'
        ]
        widgets = {
            'foliar_drench_product': forms.Select(attrs={'class': 'form-select'}),
            'quantity_on_hand': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        
        # Filter products by the user's group
        if self.group:
            self.fields['foliar_drench_product'].queryset = FoliarDrenchProduct.objects.filter(
                group=self.group
            ).order_by('product_name')
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.group:
            instance.group = self.group
        if commit:
            instance.save()
        return instance


class FoliarDrenchScheduleForm(forms.ModelForm):
    class Meta:
        model = FoliarDrenchSchedule
        fields = [
            'foliar_drench_crop', 'foliar_drench_recipe', 'scheduled_date', 'actual_date', 'year',
            'foliar_drench_applicator', 'water_mode', 'water_required_for_application', 'repeat'
        ]
        widgets = {
            'foliar_drench_crop': forms.Select(attrs={'class': 'form-select'}),
            'foliar_drench_recipe': forms.Select(attrs={'class': 'form-select'}),
            'scheduled_date': forms.DateInput(attrs={
                'class': 'form-control datepicker',
                'data-provide': 'datepicker',
                'data-date-format': 'mm/dd/yyyy'
            }),
            'actual_date': forms.DateInput(attrs={
                'class': 'form-control datepicker',
                'data-provide': 'datepicker',
                'data-date-format': 'mm/dd/yyyy'
            }),
            'year': forms.NumberInput(attrs={'class': 'form-control', 'step': '1'}),
            'foliar_drench_applicator': forms.Select(attrs={'class': 'form-select'}),
            'water_mode': forms.RadioSelect(attrs={'class': 'form-check-input'}),
            'water_required_for_application': forms.NumberInput(attrs={'class': 'form-control', 'step': '1'}),
            'repeat': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)

        self.fields['water_required_for_application'].required = False

        # Filter crops and recipes by the user's group
        if self.group:
            self.fields['foliar_drench_crop'].queryset = FoliarDrenchCrop.objects.filter(
                group=self.group
            ).order_by('crop_name')

            self.fields['foliar_drench_recipe'].queryset = FoliarDrenchRecipe.objects.filter(
                group=self.group
            ).order_by('name')

            self.fields['foliar_drench_applicator'].queryset = FoliarDrenchApplicator.objects.filter(
                group=self.group
            ).order_by('name')

    def clean(self):
        cleaned_data = super().clean()
        water_mode = cleaned_data.get('water_mode')
        water_required = cleaned_data.get('water_required_for_application')

        if water_mode == WaterMode.PER_ACRE:
            if not water_required:
                self.add_error('water_required_for_application', _('Please enter the gallons of water required per acre.'))
        elif water_mode == WaterMode.USE_APPLICATOR:
            cleaned_data['water_required_for_application'] = 0

        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.group:
            instance.group = self.group
        if commit:
            instance.save()
        return instance


class FoliarDrenchApplicatorForm(forms.ModelForm):
    class Meta:
        model = FoliarDrenchApplicator
        fields = [
            'name', 'description', 'tank_size', 'backpack', 'agitation'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'tank_size': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'backpack': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'agitation': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.group:
            instance.group = self.group
        if commit:
            instance.save()
        return instance


class FoliarDrenchScheduleImportForm(forms.Form):
    file = forms.FileField(
        label='Import Schedule JSON File',
        widget=forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': 'application/json'})
    )

class FoliarDrenchRecipeImportForm(forms.Form):
    file = forms.FileField(
        label='Import Recipe JSON File',
        widget=forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': 'application/json'})
    )
