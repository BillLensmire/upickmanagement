from django import forms
from django.utils.translation import gettext_lazy as _
from .models import (
    SoilMixIngredient, SoilMixRecipe, SoilMixRecipeItem, SoilMixBatch,
    TrayType, TrayInventory, GrowRoomZone, GrowRoomEquipment,
    SeedingPlan, SeedingBatch, IngredientInventory, WateringSchedule
)
from apps.planning.models import Supplier
from apps.plants.models import Variety


class SoilMixIngredientForm(forms.ModelForm):
    class Meta:
        model = SoilMixIngredient
        fields = [
            'name', 'category', 'supplier', 'package_size', 'package_unit',
            'price_per_package', 'description', 'npk_nitrogen', 'npk_phosphorus',
            'npk_potassium', 'retired'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'supplier': forms.Select(attrs={'class': 'form-select'}),
            'package_size': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'package_unit': forms.Select(attrs={'class': 'form-select'}),
            'price_per_package': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'npk_nitrogen': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'npk_phosphorus': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'npk_potassium': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'retired': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        
        if self.group:
            self.fields['supplier'].queryset = Supplier.objects.filter(
                group=self.group
            ).order_by('name')
            self.fields['supplier'].required = False

    def clean(self):
        cleaned_data = super().clean()
        group = self.group or self.instance.group
        name = cleaned_data.get('name')
        
        if group and name:
            qs = SoilMixIngredient.objects.filter(group=group, name__iexact=name)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                self.add_error('name', _('An ingredient with this name already exists.'))
        
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.group:
            instance.group = self.group
        if commit:
            instance.save()
        return instance


class SoilMixRecipeForm(forms.ModelForm):
    class Meta:
        model = SoilMixRecipe
        fields = ['name', 'description', 'batch_volume', 'batch_unit', 'notes', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'batch_volume': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'batch_unit': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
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


class SoilMixRecipeItemForm(forms.ModelForm):
    class Meta:
        model = SoilMixRecipeItem
        fields = ['ingredient', 'quantity', 'quantity_unit', 'notes']
        widgets = {
            'ingredient': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'quantity_unit': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        self.recipe = kwargs.pop('recipe', None)
        super().__init__(*args, **kwargs)
        
        if self.group:
            self.fields['ingredient'].queryset = SoilMixIngredient.objects.filter(
                group=self.group, retired=False
            ).order_by('category', 'name')

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.recipe:
            instance.recipe = self.recipe
        if commit:
            instance.save()
        return instance


class SoilMixBatchForm(forms.ModelForm):
    class Meta:
        model = SoilMixBatch
        fields = ['recipe', 'batch_date', 'batches_made', 'total_volume', 'volume_unit', 'notes']
        widgets = {
            'recipe': forms.Select(attrs={'class': 'form-select'}),
            'batch_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'batches_made': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'total_volume': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'volume_unit': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        
        if self.group:
            self.fields['recipe'].queryset = SoilMixRecipe.objects.filter(
                group=self.group, is_active=True
            ).order_by('name')

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.group:
            instance.group = self.group
        if commit:
            instance.save()
        return instance


class TrayTypeForm(forms.ModelForm):
    class Meta:
        model = TrayType
        fields = [
            'name', 'cell_count', 'length_inches', 'width_inches', 'depth_inches',
            'cell_volume_cubic_inches', 'supplier', 'price_per_tray', 'reusable',
            'description', 'is_active'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'cell_count': forms.NumberInput(attrs={'class': 'form-control'}),
            'length_inches': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'width_inches': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'depth_inches': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'cell_volume_cubic_inches': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'supplier': forms.Select(attrs={'class': 'form-select'}),
            'price_per_tray': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'reusable': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        
        if self.group:
            self.fields['supplier'].queryset = Supplier.objects.filter(
                group=self.group
            ).order_by('name')
            self.fields['supplier'].required = False

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.group:
            instance.group = self.group
        if commit:
            instance.save()
        return instance


class TrayInventoryForm(forms.ModelForm):
    class Meta:
        model = TrayInventory
        fields = ['tray_type', 'quantity_on_hand', 'quantity_in_use', 'notes']
        widgets = {
            'tray_type': forms.Select(attrs={'class': 'form-select'}),
            'quantity_on_hand': forms.NumberInput(attrs={'class': 'form-control'}),
            'quantity_in_use': forms.NumberInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        
        if self.group:
            self.fields['tray_type'].queryset = TrayType.objects.filter(
                group=self.group, is_active=True
            ).order_by('name')

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.group:
            instance.group = self.group
        if commit:
            instance.save()
        return instance


class GrowRoomZoneForm(forms.ModelForm):
    class Meta:
        model = GrowRoomZone
        fields = [
            'name', 'zone_type', 'tray_capacity', 'has_heat_mat', 'has_grow_lights',
            'target_temp_low', 'target_temp_high', 'target_humidity_low',
            'target_humidity_high', 'light_hours_per_day', 'description', 'is_active'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'zone_type': forms.Select(attrs={'class': 'form-select'}),
            'tray_capacity': forms.NumberInput(attrs={'class': 'form-control'}),
            'has_heat_mat': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'has_grow_lights': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'target_temp_low': forms.NumberInput(attrs={'class': 'form-control'}),
            'target_temp_high': forms.NumberInput(attrs={'class': 'form-control'}),
            'target_humidity_low': forms.NumberInput(attrs={'class': 'form-control'}),
            'target_humidity_high': forms.NumberInput(attrs={'class': 'form-control'}),
            'light_hours_per_day': forms.NumberInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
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


class GrowRoomEquipmentForm(forms.ModelForm):
    class Meta:
        model = GrowRoomEquipment
        fields = [
            'name', 'equipment_type', 'zone', 'brand', 'model_number',
            'purchase_date', 'purchase_price', 'wattage', 'description', 'is_active'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'equipment_type': forms.Select(attrs={'class': 'form-select'}),
            'zone': forms.Select(attrs={'class': 'form-select'}),
            'brand': forms.TextInput(attrs={'class': 'form-control'}),
            'model_number': forms.TextInput(attrs={'class': 'form-control'}),
            'purchase_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'purchase_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'wattage': forms.NumberInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        
        if self.group:
            self.fields['zone'].queryset = GrowRoomZone.objects.filter(
                group=self.group, is_active=True
            ).order_by('name')
            self.fields['zone'].required = False

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.group:
            instance.group = self.group
        if commit:
            instance.save()
        return instance


class SeedingPlanForm(forms.ModelForm):
    class Meta:
        model = SeedingPlan
        fields = [
            'year', 'variety', 'target_transplant_date', 'seeding_date',
            'plants_needed', 'seeds_per_cell', 'expected_germination_rate',
            'tray_type', 'soil_mix_recipe', 'grow_zone', 'status', 'notes'
        ]
        widgets = {
            'year': forms.NumberInput(attrs={'class': 'form-control'}),
            'variety': forms.Select(attrs={'class': 'form-select'}),
            'target_transplant_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'seeding_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'plants_needed': forms.NumberInput(attrs={'class': 'form-control'}),
            'seeds_per_cell': forms.NumberInput(attrs={'class': 'form-control'}),
            'expected_germination_rate': forms.NumberInput(attrs={'class': 'form-control'}),
            'tray_type': forms.Select(attrs={'class': 'form-select'}),
            'soil_mix_recipe': forms.Select(attrs={'class': 'form-select'}),
            'grow_zone': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        
        if self.group:
            self.fields['variety'].queryset = Variety.objects.filter(
                group=self.group
            ).order_by('variety_name')
            self.fields['tray_type'].queryset = TrayType.objects.filter(
                group=self.group, is_active=True
            ).order_by('name')
            self.fields['soil_mix_recipe'].queryset = SoilMixRecipe.objects.filter(
                group=self.group, is_active=True
            ).order_by('name')
            self.fields['grow_zone'].queryset = GrowRoomZone.objects.filter(
                group=self.group, is_active=True
            ).order_by('name')
            
            self.fields['tray_type'].required = False
            self.fields['soil_mix_recipe'].required = False
            self.fields['grow_zone'].required = False

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.group:
            instance.group = self.group
        if commit:
            instance.save()
        return instance


class SeedingBatchForm(forms.ModelForm):
    class Meta:
        model = SeedingBatch
        fields = [
            'seeding_plan', 'variety', 'batch_code', 'seeding_date',
            'tray_type', 'trays_used', 'cells_seeded', 'seeds_per_cell',
            'soil_mix_recipe', 'current_zone', 'status', 'germination_date',
            'germination_count', 'transplant_date', 'transplant_count', 'notes'
        ]
        widgets = {
            'seeding_plan': forms.Select(attrs={'class': 'form-select'}),
            'variety': forms.Select(attrs={'class': 'form-select'}),
            'batch_code': forms.TextInput(attrs={'class': 'form-control'}),
            'seeding_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'tray_type': forms.Select(attrs={'class': 'form-select'}),
            'trays_used': forms.NumberInput(attrs={'class': 'form-control'}),
            'cells_seeded': forms.NumberInput(attrs={'class': 'form-control'}),
            'seeds_per_cell': forms.NumberInput(attrs={'class': 'form-control'}),
            'soil_mix_recipe': forms.Select(attrs={'class': 'form-select'}),
            'current_zone': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'germination_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'germination_count': forms.NumberInput(attrs={'class': 'form-control'}),
            'transplant_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'transplant_count': forms.NumberInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        
        if self.group:
            self.fields['seeding_plan'].queryset = SeedingPlan.objects.filter(
                group=self.group
            ).order_by('-seeding_date')
            self.fields['variety'].queryset = Variety.objects.filter(
                group=self.group
            ).order_by('variety_name')
            self.fields['tray_type'].queryset = TrayType.objects.filter(
                group=self.group, is_active=True
            ).order_by('name')
            self.fields['soil_mix_recipe'].queryset = SoilMixRecipe.objects.filter(
                group=self.group, is_active=True
            ).order_by('name')
            self.fields['current_zone'].queryset = GrowRoomZone.objects.filter(
                group=self.group, is_active=True
            ).order_by('name')
            
            self.fields['seeding_plan'].required = False
            self.fields['batch_code'].required = False
            self.fields['tray_type'].required = False
            self.fields['soil_mix_recipe'].required = False
            self.fields['current_zone'].required = False

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.group:
            instance.group = self.group
        if commit:
            instance.save()
        return instance


class IngredientInventoryForm(forms.ModelForm):
    class Meta:
        model = IngredientInventory
        fields = ['ingredient', 'quantity_on_hand', 'reorder_level', 'notes']
        widgets = {
            'ingredient': forms.Select(attrs={'class': 'form-select'}),
            'quantity_on_hand': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'reorder_level': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        
        if self.group:
            self.fields['ingredient'].queryset = SoilMixIngredient.objects.filter(
                group=self.group, retired=False
            ).order_by('name')

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.group:
            instance.group = self.group
        if commit:
            instance.save()
        return instance


class WateringScheduleForm(forms.ModelForm):
    class Meta:
        model = WateringSchedule
        fields = ['zone', 'batch', 'frequency', 'method', 'notes', 'is_active']
        widgets = {
            'zone': forms.Select(attrs={'class': 'form-select'}),
            'batch': forms.Select(attrs={'class': 'form-select'}),
            'frequency': forms.Select(attrs={'class': 'form-select'}),
            'method': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)
        
        if self.group:
            self.fields['zone'].queryset = GrowRoomZone.objects.filter(
                group=self.group, is_active=True
            ).order_by('name')
            self.fields['batch'].queryset = SeedingBatch.objects.filter(
                group=self.group
            ).exclude(status__in=['TRANSPLANTED', 'FAILED']).order_by('-seeding_date')
            
            self.fields['zone'].required = False
            self.fields['batch'].required = False

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.group:
            instance.group = self.group
        if commit:
            instance.save()
        return instance
