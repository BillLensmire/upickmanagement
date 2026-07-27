from django import forms
from .models import ProducePlanOverview, UpickPlannerParent, UpickEstPlantHarvestPerPick, UpickDay, UpickSeasonPass
from django.contrib.auth.models import Group

class ProducePlanOverviewForm(forms.ModelForm):
    overall_start_date = forms.DateField(input_formats=['%m/%d/%Y'], label='Plan Start Date')
    overall_end_date = forms.DateField(input_formats=['%m/%d/%Y'], label='Plan End Date')
    spring_frost_date = forms.DateField(input_formats=['%m/%d/%Y'], label='Last Spring Frost Date')
    fall_frost_date = forms.DateField(input_formats=['%m/%d/%Y'], label='First Fall Frost Date')
    show_reminders = forms.BooleanField(required=False)

    class Meta:
        model = ProducePlanOverview
        fields = ['name', 'year', 'overall_start_date', 'overall_end_date', 'spring_frost_date', 'fall_frost_date', 'show_reminders']
        widgets = {
            'overall_start_date': forms.DateInput(format='%m/%d/%Y', attrs={
                'class': 'form-control datepicker',
                'type': 'text',
                'data-date-format': 'mm/dd/yyyy',
                'placeholder': 'MM/DD/YYYY',
                'autocomplete': 'off'
            }),
            'overall_end_date': forms.DateInput(format='%m/%d/%Y', attrs={
                'class': 'form-control datepicker',
                'type': 'text',
                'data-date-format': 'mm/dd/yyyy',
                'placeholder': 'MM/DD/YYYY',
                'autocomplete': 'off'
            }),
            'spring_frost_date': forms.DateInput(format='%m/%d/%Y', attrs={
                'class': 'form-control datepicker',
                'type': 'text',
                'data-date-format': 'mm/dd/yyyy',
                'placeholder': 'MM/DD/YYYY',
                'autocomplete': 'off'
            }),
            'fall_frost_date': forms.DateInput(format='%m/%d/%Y', attrs={
                'class': 'form-control datepicker',
                'type': 'text',
                'data-date-format': 'mm/dd/yyyy',
                'placeholder': 'MM/DD/YYYY',
                'autocomplete': 'off'
            }),
            'show_reminders': forms.CheckboxInput(attrs={'class': 'form-check-input'})
        }

class ProducePlanOverviewUpdateView(forms.ModelForm):
    overall_start_date = forms.DateField(input_formats=['%m/%d/%Y'], label='Plan Start Date')
    overall_end_date = forms.DateField(input_formats=['%m/%d/%Y'], label='Plan End Date')
    spring_frost_date = forms.DateField(input_formats=['%m/%d/%Y'], label='Last Spring Frost Date')
    fall_frost_date = forms.DateField(input_formats=['%m/%d/%Y'], label='First Fall Frost Date')
    show_reminders = forms.BooleanField(required=False)

    class Meta:
        model = ProducePlanOverview
        fields = ['name', 'year', 'overall_start_date', 'overall_end_date', 'spring_frost_date', 'fall_frost_date', 'show_reminders']
        widgets = {
            'overall_start_date': forms.DateInput(attrs={
                'class': 'form-control datepicker',
                'type': 'text',
                'data-date-format': 'mm/dd/yyyy',
                'placeholder': 'MM/DD/YYYY',
                'autocomplete': 'off'
            }),
            'overall_end_date': forms.DateInput(attrs={
                'class': 'form-control datepicker',
                'type': 'text',
                'data-date-format': 'mm/dd/yyyy',
                'placeholder': 'MM/DD/YYYY',
                'autocomplete': 'off'
            }),
            'spring_frost_date': forms.DateInput(attrs={
                'class': 'form-control datepicker',
                'type': 'text',
                'data-date-format': 'mm/dd/yyyy',
                'placeholder': 'MM/DD/YYYY',
                'autocomplete': 'off'
            }),
            'fall_frost_date': forms.DateInput(attrs={
                'class': 'form-control datepicker',
                'type': 'text',
                'data-date-format': 'mm/dd/yyyy',
                'placeholder': 'MM/DD/YYYY',
                'autocomplete': 'off'
            }),
            'show_reminders': forms.CheckboxInput(attrs={'class': 'form-check-input'})
        }

class UpickConfigurationForm(forms.ModelForm):
    class Meta:
        model = UpickPlannerParent
        fields = [
            'produce_plan_overview', 'name', 'year', 'notes', 'percent_buffer_plants', 
            'num_tickets_per_pick', 'ticket_price',
            'est_produce_sale_amount_per_pick_per_ticket',
            'est_produce_sale_amount_per_pick_per_season_pass',
            'number_of_people_per_ticket'
        ]

        labels = {
            'produce_plan_overview': 'Produce Plan',
            'name': 'U-Pick Planner Name',
            'year': 'Year',
            'notes': 'Notes',
            'percent_buffer_plants': 'Percent Buffer Plants',
            'num_tickets_per_pick': 'Number of Tickets per Pick',
            'ticket_price': 'Ticket Price',
            'est_produce_sale_amount_per_pick_per_ticket': 'Est. Produce Sale Amount per Pick per Ticket',
            'est_produce_sale_amount_per_pick_per_season_pass': 'Est. Produce Sale Amount per Pick per Season Pass',
            'number_of_people_per_ticket': 'Number of People per Ticket'
        }

        widgets = {
            'produce_plan_overview': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'year': forms.NumberInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'percent_buffer_plants': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'num_tickets_per_pick': forms.NumberInput(attrs={'class': 'form-control'}),
            'ticket_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'est_produce_sale_amount_per_pick_per_ticket': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'est_produce_sale_amount_per_pick_per_season_pass': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'number_of_people_per_ticket': forms.NumberInput(attrs={'class': 'form-control'})
        }

class UpickEstPlantHarvestPerPickForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.fields['upick_configuration'].queryset.count() == 1:
            self.fields['upick_configuration'].initial = self.fields['upick_configuration'].queryset.first()
    
    class Meta:
        model = UpickEstPlantHarvestPerPick
        fields = ['upick_configuration', 'plant', 'notes', 'est_harvest_quantity', 'harvest_units', 'percent_ticket_purchase']
        labels = {
            'upick_configuration': 'U-Pick Planner',
            'plant': 'Plant',
            'notes': 'Notes',
            'est_harvest_quantity': 'Est. Harvest Quantity',
            'harvest_units': 'Harvest Units',
            'percent_ticket_purchase': 'Percent That Will Purchase This Item'
        }
        widgets = {
            'upick_configuration': forms.Select(attrs={'class': 'form-select'}),
            'plant': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'est_harvest_quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'harvest_units': forms.Select(attrs={'class': 'form-select'}),
            'percent_ticket_purchase': forms.NumberInput(attrs={'class': 'form-control', 'step': '1.0'})
        }

class UpickDayForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.fields['upick_configuration'].queryset.count() == 1:
            self.fields['upick_configuration'].initial = self.fields['upick_configuration'].queryset.first()
    
    class Meta:
        model = UpickDay
        fields = ['upick_configuration', 'day', 'notes', 'num_picks', 'num_hours_per_pick', 'start_time_of_day', 'end_time_of_day']
        widgets = {
            'upick_configuration': forms.Select(attrs={'class': 'form-select'}),
            'day': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'num_picks': forms.NumberInput(attrs={'class': 'form-control'}),
            'num_hours_per_pick': forms.NumberInput(attrs={'class': 'form-control'}),
            'start_time_of_day': forms.TimeInput(attrs={
                'class': 'form-control timepicker',
                'type': 'time',
                'data-toggle': 'timepicker'
            }),
            'end_time_of_day': forms.TimeInput(attrs={
                'class': 'form-control timepicker',
                'type': 'time',
                'data-toggle': 'timepicker'
            }),
        }

class UpickSeasonPassForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.fields['upick_configuration'].queryset.count() == 1:
            self.fields['upick_configuration'].initial = self.fields['upick_configuration'].queryset.first()
    
    class Meta:
        model = UpickSeasonPass
        fields = [
            'upick_configuration', 'pass_type', 'notes', 'price', 'weekday_only', 'max_num_people',
            'quantity_available', 'percent_passes_used_zero', 'percent_passes_used_once',
            'percent_passes_used_twice', 'percent_passes_used_three_or_more_times',
            'average_num_picks_per_pass'
        ]
        labels = {
            'upick_configuration': 'U-Pick Planner',
            'pass_type': 'Season Pass Type (i.e. All Access Family, etc.)',
            'average_num_picks_per_pass': 'Average Number of Picks per Season Pass'
        }
        widgets = {
            'upick_configuration': forms.Select(attrs={'class': 'form-select'}),
            'pass_type': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'weekday_only': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'max_num_people': forms.NumberInput(attrs={'class': 'form-control'}),
            'quantity_available': forms.NumberInput(attrs={'class': 'form-control'}),
            'percent_passes_used_zero': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'percent_passes_used_once': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'percent_passes_used_twice': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'percent_passes_used_three_or_more_times': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'average_num_picks_per_pass': forms.NumberInput(attrs={'class': 'form-control'}),
        }
