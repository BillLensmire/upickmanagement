from django.db import models
from django.contrib.auth.models import Group
from django.core.validators import MinValueValidator

class YieldHarvestUnits:
    YIELD_HARVEST_UNITS = [
        ('OUNCES', 'Ounces'),
        ('POUNDS', 'Pounds'),
        ('GRAMS', 'Grams'),
        ('KILOGRAMS', 'Kilograms'),
        ('PINTS', 'Pints'),
        ('ITEM', 'Item'),
        ('CUPS', 'Cups')
    ]
    
class Plant(models.Model):
    SEED_TYPE_CHOICES = [
        ('VEGETABLE', 'Vegetable'),
        ('FLOWER', 'Flower'),
        ('FRUIT TREE', 'Fruit Tree'),
        ('COVER CROP', 'Cover Crop'),
        ('HERB', 'Herb'),
        ('PERENNIAL', 'Perennial'),
        ('CORN', 'Corn')
    ]
    name = models.CharField(max_length=100)
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this plant belongs to'
    )
    description = models.TextField(
        blank=True,
        null=True
    )
    research_notes = models.TextField(
        blank=True,
        null=True
    )
    ai_notes = models.TextField(
        blank=True,
        null=True
    )
    
    # Plant type
    seed_type = models.CharField(
        max_length=20,
        choices=SEED_TYPE_CHOICES,
        default='VEGETABLE'
    )
    
    # the following fields are common to a variety and a plant
    #    will supply default values to the variety
    # Planting specifications
    planting_method = models.CharField(
        help_text="Type of planting method",
        max_length=20, 
        choices=[
            ('DIRECT', 'Direct Seed'),
            ('TRANSPLANT', 'Transplant')
        ],
        default='DIRECT'
    )
    spacing_between_plants = models.IntegerField(
        help_text="Recommended spacing between plants in inches",
        default=1
    )
    spacing_between_rows = models.IntegerField(
        help_text="Recommended spacing between rows in inches",
        default=1
    )
    
    # Temperature and timing
    germination_temp_min = models.IntegerField(
        help_text="Minimum soil temperature for germination (°F)",
        null=True,
        blank=True
    )
    germination_temp_max = models.IntegerField(
        help_text="Maximum soil temperature for germination (°F)",
        null=True,
        blank=True
    )
    days_to_germinate = models.IntegerField(
        help_text="Average days from sowing to germination",
        null=True,
        blank=True
    )
    days_to_maturity = models.IntegerField(
        help_text="Days from transplant/direct seeding to harvest",
        null=True,
        blank=True
    )
    days_from_seed_to_transplant = models.IntegerField(
        help_text="Days from seed starting to transplanting",
        null=True,
        blank=True
    )
    days_from_frost_to_transplant = models.IntegerField(
        help_text="Number of days after last frost date to transplant",
        null=True,
        blank=True
    )
    
    # Plant characteristics
    height_inches = models.IntegerField(
        help_text="Average height at maturity in inches"
    )
    
    # Additional info
    is_perennial = models.BooleanField(default=False)
    companion_plants = models.ManyToManyField('self', blank=True, symmetrical=True)
    
    # Yield estimates
    # number of fruit this plant will yield per season - low estimate
    #  for root crops, this may not be useful.
    # for flowering plants, this may not be useful.
    estimated_yield_per_season_low = models.IntegerField(
        help_text="Estimated yield per plant per season (low estimate)",
        default=1,
        validators=[MinValueValidator(1)]
    )
    # number of fruit this plant will yield per season - high estimate
    #  for root crops, this may not be useful.
    # for flowering plants, this may not be useful.
    estimated_yield_per_season_high = models.IntegerField(
        help_text="Estimated yield per plant per season (high estimate)",
        default=1,
        validators=[MinValueValidator(1)]
    )
    # number of fruit this plant will yield per week - low estimate
    #  for root crops, this may not be useful.
    # for flowering plants, this may not be useful.
    estimated_yield_per_week_low = models.IntegerField(
        help_text="Estimated yield per plant per week (low estimate)",
        default=1,
        validators=[MinValueValidator(1)]
    )
    # number of fruit this plant will yield per week - high estimate
    #  for root crops, this may not be useful.
    # for flowering plants, this may not be useful.
    estimated_yield_per_week_high = models.IntegerField(
        help_text="Estimated yield per plant per week (high estimate)",
        default=1,
        validators=[MinValueValidator(1)]
    )
    yield_unit = models.CharField(
        help_text="Unit of yield",
        max_length=10,
        choices=YieldHarvestUnits.YIELD_HARVEST_UNITS,
        default='POUNDS'
    )

    # ROOT_SINGLE -- carrots, beats, garlic, etc
    # ROOT_MULTIPLE -- potatoes, sweet potatoes, etc
    # FRUIT_SINGLE -- strawberries, blueberries, raspberries, etc
    # FRUIT_MULTIPLE -- tomatoes, peppers, cucumbers, etc
    # FLOWER_SINGLE -- sunflowers hybrid, daisies, dandelions, etc
    # FLOWER_MULTIPLE -- roses, lilies, tulips, etc    
    # HERB -- herbs, etc    
    
    PRODUCE_CLASS = [
        ('ROOT_SINGLE', 'Root (Single)'),
        ('ROOT_MULTIPLE', 'Root (Multiple)'),
        ('FRUIT_SINGLE', 'Fruit (Single)'),
        ('FRUIT_MULTIPLE', 'Fruit (Multiple)'),
        ('FLOWER_SINGLE', 'Flower (Single)'),
        ('FLOWER_MULTIPLE', 'Flower (Multiple)'),
        ('HERB', 'Herb')
    ]
    produce_class = models.CharField(
        help_text="Produce class",
        max_length=20,
        choices=PRODUCE_CLASS,
        default='ROOT_SINGLE'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


        
# A variety belongs to a plant and where the fields have similar names, the Plant will
#   supply the default values
class Variety(models.Model):
    variety_plant = models.ForeignKey(
        Plant,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The variety for a plant'
    )
    group = models.ForeignKey(
       Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this variety belongs to'
    )
    variety_open_pollinated = models.BooleanField(
        default=False,
        help_text="Is this variety open-pollinated?"
    )
    variety_plan_to_save_seed = models.BooleanField(
        default=False,
        help_text="Do you plan to save seed from this variety?"
    )
    variety_name = models.CharField(
        max_length=100,
        help_text="The name of this variety"
    )
    variety_description = models.TextField(
        blank=True,
        help_text="A description of this variety"
    )

    # Planting specifications
    variety_planting_method = models.CharField(
        max_length=20,
        help_text="Type of planting method",
        choices=[
            ('DIRECT', 'Direct Seed'),
            ('TRANSPLANT', 'Transplant'),
            ('ROOT_DIVIDING', 'Root Dividing'),
            ('CUTTINGS', 'Cuttings')
        ],
        default='DIRECT'
    )
    variety_spacing_between_plants = models.IntegerField(
        help_text="Recommended spacing between plants in inches",
        default=1
    )
    variety_spacing_between_rows = models.IntegerField(
        help_text="Recommended spacing between rows in inches",
        default=1
    )
    variety_days_to_maturity = models.IntegerField(
        help_text="Days from transplant/direct seeding to harvest",
        default=60
    )
    variety_days_from_seed_to_transplant = models.IntegerField(
        help_text="Days from seed starting to transplanting",
        default=14
    )
    variety_days_from_frost_to_transplant = models.IntegerField(
        help_text="Number of days after last frost date to transplant",
        default=0
    )
    # Seasonal timing
    variety_planting_season = models.CharField(
        max_length=20,
        help_text="The season this variety is best planted in",
        choices=[
            ('SPRING', 'Spring'),
            ('SUMMER', 'Summer'),
            ('FALL', 'Fall'),
            ('WINTER', 'Winter')
        ],
        default='SPRING'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.variety_name}"

    class Meta:
        ordering = ['variety_name']
