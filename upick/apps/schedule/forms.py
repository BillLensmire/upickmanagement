from django import forms
from .models import TodoTask, TodoList, PlantingSchedule, GardenBed, SoilAmendmentType, SoilAmendmentSchedule, PredefinedGrowthStage, IndustryPlantProfile, IndustryGrowthStage, PredefinedAmendmentClass
from apps.plants.models import Variety, Plant
from apps.perennialplants.models import PerennialPlant
from django.db.models import Q
from django.forms import DateInput
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column

class TodoTaskForm(forms.ModelForm):
    """Form for creating and updating Todo Tasks"""
    
    # Add custom date field to handle mm/dd/yyyy format
    due_date = forms.DateField(
        required=False,
        input_formats=['%m/%d/%Y', '%Y-%m-%d'],
        widget=DateInput(attrs={
            'class': 'form-control datepicker', 
            'data-date-format': 'mm/dd/yyyy',
            'placeholder': 'MM/DD/YYYY',
            'autocomplete': 'off'
        })
    )
    
    tasklist = forms.ModelChoiceField(
        queryset=TodoList.objects.none(),
        empty_label='Select a Task List',
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=True
    )
    
    class Meta:
        model = TodoTask
        fields = ['title', 'tasklist', 'description', 'due_date', 'priority', 'status', 
                  'garden_bed', 'planting_schedule']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'tasklist': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'priority': forms.Select(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'garden_bed': forms.Select(attrs={'class': 'form-control'}),
            'planting_schedule': forms.Select(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)
        
        if self.request and self.request.user.groups.exists():   

            # Make tasklist required
            self.fields['tasklist'].required = True
            
            # Make garden_bed required
            self.fields['garden_bed'].required = False
            
            # Make planting_schedule required
            self.fields['planting_schedule'].required = False
    

class TodoListForm(forms.ModelForm):
    """Form for creating and updating Todo Lists"""
    
    class Meta:
        model = TodoList
        fields = ['title', 'description']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class PlantingScheduleForm(forms.ModelForm):
    """Form for creating and updating Planting Schedules"""
    
    # Add custom date fields to handle mm/dd/yyyy format
    inside_planting_date = forms.DateField(
        required=False,  # Default to False, we'll set it dynamically in __init__
        input_formats=['%m/%d/%Y', '%Y-%m-%d'],
        error_messages={'required': 'Inside planting date is required for transplant varieties.'},
        widget=forms.DateInput(attrs={
            'class': 'form-control datepicker',
            'data-date-format': 'mm/dd/yyyy',
            'placeholder': 'MM/DD/YYYY',
            'autocomplete': 'off'
        })
    )
    
    outside_planting_date = forms.DateField(
        required=True,
        input_formats=['%m/%d/%Y', '%Y-%m-%d'],
        error_messages={'required': 'Outside planting date is required.'},
        widget=forms.DateInput(attrs={
            'class': 'form-control datepicker',
            'data-date-format': 'mm/dd/yyyy',
            'placeholder': 'MM/DD/YYYY',
            'autocomplete': 'off'
        })
    )
    
    harvest_date = forms.DateField(
        required=True,
        input_formats=['%m/%d/%Y', '%Y-%m-%d'],
        error_messages={'required': 'Harvest date is required.'},
        widget=forms.DateInput(attrs={
            'class': 'form-control datepicker',
            'data-date-format': 'mm/dd/yyyy',
            'placeholder': 'MM/DD/YYYY',
            'autocomplete': 'off'
        })
    )
    
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3})
    )
    
    location_notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2})
    )
    
    quantity_to_plant = forms.IntegerField(
        label='Quantity to Plant (direct seed or transplant)',
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    manual_dates = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        help_text='Set this to True if the dates are manually set'
    )

    class Meta:
        model = PlantingSchedule
        fields = ['garden_bed', 'variety', 'quantity', 'rows', 
                 'inside_planting_date', 'outside_planting_date', 'harvest_date', 'notes', 'location_notes',
                 'quantity_to_plant', 'manual_dates'] 
        widgets = {
            'quantity_to_plant': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'location_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'garden_bed': forms.Select(attrs={'class': 'form-control'}),
            'variety': forms.Select(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'rows': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'manual_dates': forms.CheckboxInput(attrs={'class': 'form-check-input'})
        }
    
    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        self.produceplanoverviewid = kwargs.pop('produceplanoverviewid', None)
        super().__init__(*args, **kwargs)
        
        if self.request and self.request.user.groups.exists():
            # Filter garden beds by user's groups
            self.fields['garden_bed'].queryset = GardenBed.objects.filter(
                group__in=self.request.user.groups.all()
            )
            
            # Filter varieties by user's groups
            self.fields['variety'].queryset = Variety.objects.filter(
                Q(variety_plant__group__in=self.request.user.groups.all()) | Q(variety_plant__group=None)
            ).select_related('variety_plant')
            
            # Make garden_bed required
            self.fields['garden_bed'].required = True

            # Make variety required
            self.fields['variety'].required = True
            
        # Set inside_planting_date required based on variety's planting method
        # For existing instances with a variety
        if self.instance and self.instance.pk and self.instance.variety:
            if self.instance.variety.variety_planting_method == 'TRANSPLANT':
                self.fields['inside_planting_date'].required = True
            else:
                self.fields['inside_planting_date'].required = False
            
    def clean(self):
        cleaned_data = super().clean()
        
        # Get the variety from the cleaned data
        variety = cleaned_data.get('variety')
        inside_planting_date = cleaned_data.get('inside_planting_date')
        
        # Check if inside_planting_date is required based on variety's planting method
        if variety and variety.variety_planting_method == 'TRANSPLANT' and not inside_planting_date:
            self.add_error('inside_planting_date', 'Inside planting date is required for transplant varieties.')
            
        return cleaned_data


class SoilAmendmentTypeForm(forms.ModelForm):
    class Meta:
        model = SoilAmendmentType
        fields = ['name', 'effective_days']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'effective_days': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('name', css_class='col-md-8'),
                Column('effective_days', css_class='col-md-4')
            ),
            Submit('submit', 'Save', css_class='btn btn-success mt-3')
        )


class SoilAmendmentSchedulePlanForm(forms.ModelForm):
    new_amendment_type_name = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        help_text='If not found in the list, enter a new type name to save for future use.'
    )

    class Meta:
        model = SoilAmendmentSchedule
        fields = ['plant_schedule', 'schedule_type', 'amendment_type', 'applied', 'growth_stage', 'peak_need_from_planting_day_low', 'peak_need_from_planting_day_high']
        widgets = {
            'plant_schedule': forms.Select(attrs={'class': 'form-select'}),
            'schedule_type': forms.Select(attrs={'class': 'form-select'}),
            'amendment_type': forms.Select(attrs={'class': 'form-select'}),
            'applied': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'growth_stage': forms.Select(attrs={'class': 'form-select'}),
            'peak_need_from_planting_day_low': forms.NumberInput(attrs={'class': 'form-control'}),
            'peak_need_from_planting_day_high': forms.NumberInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        self.produce_plan = kwargs.pop('produce_plan', None)
        super().__init__(*args, **kwargs)

        group = None
        if self.produce_plan and getattr(self.produce_plan, 'group', None):
            group = self.produce_plan.group
        elif self.request and self.request.user.groups.exists():
            group = self.request.user.groups.first()

        if group:
            self.fields['amendment_type'].queryset = SoilAmendmentType.objects.filter(group=group).order_by('name')
            self.fields['growth_stage'].queryset = PredefinedGrowthStage.objects.all().order_by('annual_plant__name', 'perennial_plant__name', 'order', 'code')
            if self.produce_plan:
                self.fields['plant_schedule'].queryset = PlantingSchedule.objects.filter(produce_plan=self.produce_plan, garden_bed__group=group).order_by('variety__variety_plant__name')
            else:
                self.fields['plant_schedule'].queryset = PlantingSchedule.objects.none()
        else:
            self.fields['amendment_type'].queryset = SoilAmendmentType.objects.none()
            self.fields['growth_stage'].queryset = PredefinedGrowthStage.objects.none()
            self.fields['plant_schedule'].queryset = PlantingSchedule.objects.none()

        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('plant_schedule', css_class='col-md-6'),
            ),
            Row(
                Column('schedule_type', css_class='col-md-6'),
                Column('applied', css_class='col-md-6'),
            ),
            Row(
                Column('amendment_type', css_class='col-md-6'),
                Column('new_amendment_type_name', css_class='col-md-6'),
            ),
            Row(
                Column('growth_stage', css_class='col-md-12'),
            ),
            Row(
                Column('peak_need_from_planting_day_low', css_class='col-md-6'),
                Column('peak_need_from_planting_day_high', css_class='col-md-6'),
            ),
            Submit('submit', 'Save', css_class='btn btn-success mt-3')
        )

    def clean(self):
        cleaned_data = super().clean()
        selected = cleaned_data.get('amendment_type')
        new_name = (cleaned_data.get('new_amendment_type_name') or '').strip()

        if selected and new_name:
            self.add_error('new_amendment_type_name', 'Choose an existing type OR enter a new type, not both.')
        if not selected and not new_name:
            self.add_error('amendment_type', 'Select an amendment type or enter a new one.')
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        new_name = (self.cleaned_data.get('new_amendment_type_name') or '').strip()
        if new_name:
            group = None
            if self.produce_plan and getattr(self.produce_plan, 'group', None):
                group = self.produce_plan.group
            elif self.request and self.request.user.groups.exists():
                group = self.request.user.groups.first()

            amendment_type, _ = SoilAmendmentType.objects.get_or_create(group=group, name=new_name)
            instance.amendment_type = amendment_type

        if commit:
            instance.save()
        return instance


class GrowthStageForm(forms.ModelForm):
    class Meta:
        model = PredefinedGrowthStage
        fields = ['annual_plant', 'perennial_plant', 'code', 'name', 'order', 'retired']
        widgets = {
            'annual_plant': forms.Select(attrs={'class': 'form-select'}),
            'perennial_plant': forms.Select(attrs={'class': 'form-select'}),
            'code': forms.TextInput(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
            'retired': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)

        if self.request and self.request.user.groups.exists():
            group = self.request.user.groups.first()
            self.fields['annual_plant'].queryset = self.fields['annual_plant'].queryset.filter(group=group)
            self.fields['perennial_plant'].queryset = self.fields['perennial_plant'].queryset.filter(group=group)

        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('annual_plant', css_class='col-md-4'),
                Column('perennial_plant', css_class='col-md-4'),
                Column('code', css_class='col-md-2'),
                Column('order', css_class='col-md-2'),
                Column('retired', css_class='col-md-2'),
            ),
            Row(
                Column('name', css_class='col-md-8'),
            ),
            Submit('submit', 'Save', css_class='btn btn-success mt-3')
        )


class GrowthStageImportForm(forms.Form):
    target_annual_plant = forms.ModelChoiceField(
        queryset=Plant.objects.none(),
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Import into annual plant'
    )
    target_perennial_plant = forms.ModelChoiceField(
        queryset=PerennialPlant.objects.none(),
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Import into perennial plant'
    )
    predefined_plant_profile = forms.ModelChoiceField(
        queryset=IndustryPlantProfile.objects.all(),
        required=True,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Predefined plant profile'
    )
    stages = forms.ModelMultipleChoiceField(
        queryset=IndustryGrowthStage.objects.none(),
        required=True,
        widget=forms.CheckboxSelectMultiple,
        label='Stages to import'
    )

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)

        group = None
        if self.request and self.request.user.groups.exists():
            group = self.request.user.groups.first()

        if group:
            self.fields['target_annual_plant'].queryset = Plant.objects.filter(group=group).order_by('name')
            self.fields['target_perennial_plant'].queryset = PerennialPlant.objects.filter(group=group).order_by('name')

        profile = None
        if self.is_bound:
            try:
                profile_id = self.data.get('predefined_plant_profile')
                if profile_id:
                    profile = IndustryPlantProfile.objects.filter(id=profile_id).first()
            except (TypeError, ValueError):
                profile = None
        else:
            profile = self.initial.get('predefined_plant_profile')

        if profile:
            self.fields['stages'].queryset = IndustryGrowthStage.objects.filter(plant_profile=profile).order_by('order', 'code')
        else:
            self.fields['stages'].queryset = IndustryGrowthStage.objects.none()

        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('target_annual_plant', css_class='col-md-6'),
                Column('target_perennial_plant', css_class='col-md-6'),
            ),
            Row(
                Column('predefined_plant_profile', css_class='col-md-6'),
            ),
            Row(
                Column('stages', css_class='col-md-12'),
            ),
            Submit('submit', 'Import', css_class='btn btn-primary mt-3')
        )

    def clean(self):
        cleaned_data = super().clean()
        annual = cleaned_data.get('target_annual_plant')
        perennial = cleaned_data.get('target_perennial_plant')
        if annual and perennial:
            self.add_error('target_annual_plant', 'Choose an annual plant OR a perennial plant, not both.')
        if not annual and not perennial:
            self.add_error('target_annual_plant', 'Choose a plant to import into (annual or perennial).')
        return cleaned_data


class PredefinedAmendmentClassForm(forms.ModelForm):
    class Meta:
        model = PredefinedAmendmentClass
        fields = ['name', 'effective_days']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'effective_days': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('name', css_class='col-md-8'),
                Column('effective_days', css_class='col-md-4')
            ),
            Submit('submit', 'Save', css_class='btn btn-success mt-3')
        )
