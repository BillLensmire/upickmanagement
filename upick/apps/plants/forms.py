from django import forms
from .models import Plant

class PlantForm(forms.ModelForm):
    class Meta:
        model = Plant
        fields = '__all__'

        labels = {
                'name': 'Plant Name',
                'description': 'Description',
                'seed_type': 'Seed Type',
                'planting_method': 'Planting Method',
                'spacing_between_plants': 'Spacing Between Plants',
                'spacing_between_rows': 'Spacing Between Rows',
                'germination_temp_min': 'Germination Temperature (Min)',
                'germination_temp_max': 'Germination Temperature (Max)',
                'days_to_germinate': 'Days to Germinate',
                'days_to_maturity': 'Days to Maturity',
                'days_from_seed_to_transplant': 'Days from Seed to Transplant',
                'days_from_frost_to_transplant': 'Days from Frost to Transplant',
                'height_inches': 'Height at Maturity (inches)',
                'is_perennial': 'Is Perennial',
                'companion_plants': 'Companion Plants',
                'research_notes': 'Research Notes',
                'estimated_yield_per_season_low': 'Estimated Yield per Season Low',
                'estimated_yield_per_season_high': 'Estimated Yield per Season High',
                'estimated_yield_per_week_low': 'Low Weekly Yield (for Vegetables)',
                'estimated_yield_per_week_high': 'High Weekly Yield (for Vegetables)',
                'yield_unit': 'Yield Unit',
                'produce_class': 'Produce Class',
                'ai_notes': 'AI Notes'
            }
