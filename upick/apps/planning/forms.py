from django import forms
from .models import GardenConfiguration, AnnualPlantPurchaseRecord, AnnualPlantPurchaseItem, AnnualPlantPurchaseDocument
from django.forms.widgets import DateInput
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Field, Submit, Button

class GardenConfigurationForm(forms.ModelForm):
    class Meta:
        model = GardenConfiguration
        fields = ['default_bed_length', 'default_bed_width', 'growing_zone']

class AnnualPlantPurchaseRecordForm(forms.ModelForm):
    class Meta:
        model = AnnualPlantPurchaseRecord
        fields = [
            'supplier', 'purchase_date', 'expected_delivery_date',
            'deposit_amount', 'shipping_cost', 'tax_amount', 'notes'
        ]
        widgets = {
            'purchase_date': DateInput(
                attrs={'class': 'form-control datepicker', 'data-date-format': 'mm/dd/yyyy', 'autocomplete': 'off', 'placeholder': 'MM/DD/YYYY'}
            ),
            'expected_delivery_date': DateInput(
                attrs={'class': 'form-control datepicker', 'data-date-format': 'mm/dd/yyyy', 'autocomplete': 'off', 'placeholder': 'MM/DD/YYYY'}
            ),
            'deposit_amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'shipping_cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'tax_amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'notes': forms.Textarea(attrs={'rows': 4}),
        }

class AnnualPlantPurchaseItemForm(forms.ModelForm):
    class Meta:
        model = AnnualPlantPurchaseItem
        fields = [
            'plant', 'variety', 'quantity', 'unit_price', 'royalty_fee', 'plant_size', 'notes'
        ]
        widgets = {
            'plant': forms.Select(attrs={'class': 'form-select'}),
            'variety': forms.Select(attrs={'class': 'form-select'}),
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
                    item.total_calculated_cost = (item.quantity * item.unit_price) + item.royalty_fee
                else:
                    item.total_calculated_cost = item.quantity * item.unit_price
                self.instance.purchase_record.total_purchase_calculated_cost += item.total_calculated_cost
                item.save()
            if self.instance.purchase_record.shipping_cost:
                self.instance.purchase_record.total_purchase_calculated_cost += self.instance.purchase_record.shipping_cost
            if self.instance.purchase_record.tax_amount:
                self.instance.purchase_record.total_purchase_calculated_cost += self.instance.purchase_record.tax_amount
            self.instance.purchase_record.save()

    def save(self, *args, **kwargs):
        instance = super().save(*args, **kwargs)
        if self.instance.purchase_record:
            self.instance.purchase_record.save()
        return instance

class DocumentForm(forms.ModelForm):
    class Meta:
        model = AnnualPlantPurchaseDocument
        fields = ['file', 'short_description']
        widgets = {
            'file': forms.FileInput(attrs={'class': 'form-control'}),
            'short_description': forms.TextInput(attrs={'class': 'form-control'})
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Field('file', css_class='form-control mb-3'),
            Field('short_description', css_class='form-control mb-3'),
            Submit('submit', 'Save', css_class='btn btn-primary'),
            Button('cancel', 'Cancel', css_class='btn btn-secondary', onclick="window.history.back()")
        )