from django import forms
from django.utils import timezone
from .models import (
    PerennialPlant, PerennialPlantPurchaseRecord, PerennialPlantPurchaseItem, 
    PerennialPlantYearlyApplicationList, PerennialPlantYearTask, PerennialPlantPurchaseDocument
)
from django.forms.widgets import DateInput, FileInput

class PerennialPlantForm(forms.ModelForm):
    class Meta:
        model = PerennialPlant
        fields = [
            # Basic information
            'name', 'plant_type', 'description', 'root_stock',
            'spacing_between_plants', 'spacing_between_rows', 'years_to_maturity',
            'pruning_season',
            'pruning_notes', 'harvest_start_date', 'harvest_end_date',
            'height_at_maturity', 'width_at_maturity',
            'pollination_requirements', 'disease_resistance', 'pest_susceptibility',
            'supplier', 'research_notes'
        ]
        widgets = {
            # Date inputs with Bootstrap 5 datepicker
            'harvest_start_date': DateInput(
                attrs={
                    'class': 'form-control datepicker', 
                    'data-date-format': 'mm/dd', 
                    'autocomplete': 'off', 
                    'placeholder': 'MM/DD',
                    'type': 'text'  # Use text type instead of date
                }
            ),
            'harvest_end_date': DateInput(
                attrs={
                    'class': 'form-control datepicker', 
                    'data-date-format': 'mm/dd', 
                    'autocomplete': 'off', 
                    'placeholder': 'MM/DD',
                    'type': 'text'  # Use text type instead of date
                }
            ),
            # Text area fields
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
            'pruning_notes': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
            'pollination_requirements': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'disease_resistance': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'pest_susceptibility': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'research_notes': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['plant_type'].choices = sorted(self.fields['plant_type'].choices, key=lambda x: x[1])
        
        # Format date fields to MM/DD format for display
        if self.instance and self.instance.pk:
            # If we have a harvest_start_date, format it as MM/DD
            if self.instance.harvest_start_date:
                formatted_start = self.instance.harvest_start_date.strftime('%m/%d')
                self.initial['harvest_start_date'] = formatted_start
            
            # If we have a harvest_end_date, format it as MM/DD
            if self.instance.harvest_end_date:
                formatted_end = self.instance.harvest_end_date.strftime('%m/%d')
                self.initial['harvest_end_date'] = formatted_end
        
    def clean_harvest_start_date(self):
        """Process harvest_start_date when it's in MM/DD format without a year"""
        harvest_start_date = self.cleaned_data.get('harvest_start_date')
        
        # If no date is provided, return None
        if not harvest_start_date:
            return None
            
        # If it's already a date object, return it
        from datetime import datetime, date
        if isinstance(harvest_start_date, date):
            return harvest_start_date
            
        # If it's in YYYY-MM-DD format from the JavaScript conversion
        if isinstance(harvest_start_date, str) and harvest_start_date.count('-') == 2:
            try:
                # Django will try to parse it as YYYY-MM-DD
                return harvest_start_date
            except Exception:
                pass
                
        # Try to parse MM/DD format
        if isinstance(harvest_start_date, str):
            try:
                import re
                from django.utils import timezone
                # Check for MM/DD format
                if '/' in harvest_start_date:
                    parts = harvest_start_date.split('/')
                    if len(parts) == 2:
                        month, day = parts
                        current_year = timezone.now().year
                        # Create a date object with the current year
                        try:
                            return date(current_year, int(month), int(day))
                        except ValueError:
                            # Invalid date like February 31 - let Django handle this error
                            pass
            except Exception:
                # If any error occurs, fall back to letting Django handle it
                pass
                
        # Return the value as-is and let Django's validation handle it
        return harvest_start_date
        
    def clean_harvest_end_date(self):
        """Process harvest_end_date when it's in MM/DD format without a year"""
        harvest_end_date = self.cleaned_data.get('harvest_end_date')
        
        # If no date is provided, return None
        if not harvest_end_date:
            return None
            
        # If it's already a date object, return it
        from datetime import datetime, date
        if isinstance(harvest_end_date, date):
            return harvest_end_date
            
        # If it's in YYYY-MM-DD format from the JavaScript conversion
        if isinstance(harvest_end_date, str) and harvest_end_date.count('-') == 2:
            try:
                # Django will try to parse it as YYYY-MM-DD
                return harvest_end_date
            except Exception:
                pass
                
        # Try to parse MM/DD format
        if isinstance(harvest_end_date, str):
            try:
                import re
                from django.utils import timezone
                # Check for MM/DD format
                if '/' in harvest_end_date:
                    parts = harvest_end_date.split('/')
                    if len(parts) == 2:
                        month, day = parts
                        current_year = timezone.now().year
                        # Create a date object with the current year
                        try:
                            return date(current_year, int(month), int(day))
                        except ValueError:
                            # Invalid date like February 31 - let Django handle this error
                            pass
            except Exception:
                # If any error occurs, fall back to letting Django handle it
                pass
                
        # Return the value as-is and let Django's validation handle it
        return harvest_end_date
        

class PerennialPlantPurchaseRecordForm(forms.ModelForm):
    class Meta:
        model = PerennialPlantPurchaseRecord
        fields = [
            'supplier', 'purchase_date', 'expected_delivery_date',
            'deposit_amount', 'shipping_cost', 'tax_amount', 'other_cost', 'notes'
        ]
        widgets = {
            'purchase_date': DateInput(
                attrs={'type': 'date', 'class': 'form-control datepicker', 'data-date-format': 'mm/dd/yyyy', 'autocomplete': 'off', 'placeholder': 'MM/DD/YYYY'}
            ),
            'deposit_amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'shipping_cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'tax_amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'other_cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'expected_delivery_date': DateInput(
                attrs={'type': 'date', 'class': 'form-control datepicker', 'data-date-format': 'mm/dd/yyyy', 'autocomplete': 'off', 'placeholder': 'MM/DD/YYYY'}
            ),
            'notes': forms.Textarea(attrs={'rows': 4}),
        }


class PerennialPlantPurchaseItemForm(forms.ModelForm):
    class Meta:
        model = PerennialPlantPurchaseItem
        fields = [
            'perennialplant', 'quantity', 'unit_price', 'royalty_fee', 'plant_size', 'notes', 'total_calculated_cost'
        ]
        widgets = {
            'perennialplant': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'unit_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'royalty_fee': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'plant_size': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        
    def __init__(self, *args, **kwargs):
        purchase_record = kwargs.pop('purchase_record', None)
        purchase_record_items = kwargs.pop('purchase_record_items', None)
        super().__init__(*args, **kwargs)
        if purchase_record:
            self.instance.purchase_record = purchase_record
            self.instance.purchase_record.total_purchase_calculated_cost = 0
        if purchase_record_items:
            for item in purchase_record_items:
                if item.royalty_fee:
                    item.total_calculated_cost = (item.quantity * item.unit_price) + (item.quantity * item.royalty_fee)
                else:
                    item.total_calculated_cost = item.quantity * item.unit_price
                self.instance.purchase_record.total_purchase_calculated_cost += item.total_calculated_cost
                item.save()
            if self.instance.purchase_record.tax_amount:
                self.instance.purchase_record.total_purchase_calculated_cost += self.instance.purchase_record.tax_amount
            if self.instance.purchase_record.shipping_cost:
                self.instance.purchase_record.total_purchase_calculated_cost += self.instance.purchase_record.shipping_cost
            if self.instance.purchase_record.other_cost:
                self.instance.purchase_record.total_purchase_calculated_cost += self.instance.purchase_record.other_cost
            self.instance.purchase_record.save()

    def save(self, *args, **kwargs):
        instance = super().save(*args, **kwargs)
        if self.instance.purchase_record:
            self.instance.purchase_record.save()
        return instance

class PerennialPlantYearlyApplicationListForm(forms.ModelForm):
    class Meta:
        model = PerennialPlantYearlyApplicationList
        fields = [
            'plant_class', 'title', 'description', 'is_template'
        ]
        widgets = {
            'plant_class': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'is_template': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class PerennialPlantYearTaskForm(forms.ModelForm):
    class Meta:
        model = PerennialPlantYearTask
        fields = [
            'title', 'description', 'due_date', 'status'
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'due_date': DateInput(
                attrs={'type': 'date', 'class': 'form-control datepicker', 'data-date-format': 'mm/dd/yyyy'}
            ),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }
        
    def __init__(self, *args, **kwargs):
        application_list = kwargs.pop('application_list', None)
        super().__init__(*args, **kwargs)
        if application_list:
            self.instance.perennialplantyearlyapplicationlist = application_list


class PerennialPlantPurchaseDocumentForm(forms.ModelForm):
    class Meta:
        model = PerennialPlantPurchaseDocument
        fields = ['file', 'short_description']
        widgets = {
            'file': FileInput(attrs={'class': 'form-control'}),
            'short_description': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter a brief description of the document'})
        }
    
    def __init__(self, *args, **kwargs):
        self.purchase_record = kwargs.pop('purchase_record', None)
        super().__init__(*args, **kwargs)
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.purchase_record:
            instance.perennial_plant_purchase_record = self.purchase_record
        if commit:
            instance.save()
        return instance

# FinancialAnalysisForm removed


# FinancialAnalysisPlantItemForm removed


# FinancialAnalysisPlantItemFormSet removed


# FinancialAnalysisCapitalCostForm removed


# FinancialAnalysisMaintenanceTaskForm removed


# FinancialAnalysisPlantItemInlineFormSet removed


# PerennialPlantAnalysisForm removed
