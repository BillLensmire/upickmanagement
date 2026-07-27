from django.db import models
from django.contrib.auth.models import Group
from apps.plants.models import Plant, Variety, YieldHarvestUnits
from django.core.validators import MinValueValidator, MaxValueValidator
from datetime import datetime

class ProducePlanOverview(models.Model):
    group = models.ForeignKey(
       Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this produce plan overview belongs to'
    )
    name = models.CharField(max_length=100, null=True, blank=True)
    description = models.TextField(
        blank=True)
    overall_start_date = models.DateField(
        help_text="First date produce can be available for Picking"
    )
    overall_end_date = models.DateField(
        help_text="Last date produce can be available for Picking"
    )
    year = models.IntegerField(
        null=True, 
        blank=True)
    
    # Growing Season
    spring_frost_date = models.DateField(
        default=datetime.now,
        null=True,
        blank=True,
        help_text="Average last frost date in spring"
    )
    fall_frost_date = models.DateField(
        default=datetime.now,
        null=True,
        blank=True,
        help_text="Average first frost date in fall"
    )
    
    show_reminders = models.BooleanField(
        default=False,
        help_text="Show the dates of the produce plan overview on the reminders page"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} {self.year}"

    def calculated_upick_num_days(self):
        return abs((self.overall_end_date - self.overall_start_date).days)
    
    calculated_upick_num_days = property(calculated_upick_num_days)
    
    def calculated_upick_num_weeks(self):
        return abs((self.overall_end_date - self.overall_start_date).days / 7)
    
    calculated_upick_num_weeks = property(calculated_upick_num_weeks)
    
    def calculated_upick_num_months(self):
        return abs((self.overall_end_date - self.overall_start_date).days / 30)
    
    calculated_upick_num_months = property(calculated_upick_num_months)
    
    class Meta:
        verbose_name = "U-Pick Year Setting"
        verbose_name_plural = "U-Pick Year Settings"

class UpickPlannerParent(models.Model):
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this upick configuration belongs to'
    )
    # overview gives the start and end of the upick year
    produce_plan_overview = models.ForeignKey(ProducePlanOverview, on_delete=models.CASCADE, related_name='upick_configurations')
    name = models.CharField(
        max_length=100,
        help_text="Name of the upick configuration"
    )
    year = models.IntegerField(
        help_text="Year of the upick configuration"
    )
    notes = models.TextField(blank=True, null=True)
    # percent amount of extra plants to plant for buffer
    percent_buffer_plants = models.FloatField(
        help_text="Percent of plants to be used as buffer",
        validators=[MinValueValidator(0.00), MaxValueValidator(100.00)],
        default=2.00
    )
    num_tickets_per_pick = models.IntegerField(
        help_text="Number of tickets per pick",
        validators=[MinValueValidator(1)],
        default=10
    )
    number_of_people_per_ticket = models.IntegerField(
        help_text="Number of people per ticket",
        validators=[MinValueValidator(1)],
        default=2
    )
    ticket_price = models.FloatField(
        help_text="Price per ticket",
        validators=[MinValueValidator(0.00)],
        default=5.00
    )
    
    est_produce_sale_amount_per_pick_per_ticket = models.FloatField(
        help_text="Est. sale amount per pick per ticket",
        validators=[MinValueValidator(0.00)],
        default=25.00
    )
    
    est_produce_sale_amount_per_pick_per_season_pass = models.FloatField(
        help_text="Est. sale amount per pick per season pass",
        validators=[MinValueValidator(0.00)],
        default=25.00
    )
    
    def __str__(self):
        return f"{self.name} {self.year} Upick Configuration"
    
    class Meta:
        verbose_name = "Upick Configuration"
        verbose_name_plural = "Upick Configurations"

# this table will estimate the amount of produce that will be harvested by a picker per pick
class UpickEstPlantHarvestPerPick(models.Model):
    upick_configuration = models.ForeignKey(
        UpickPlannerParent, 
        on_delete=models.CASCADE, 
        related_name='plant_harvests'
    )
    plant = models.ForeignKey(
        Plant, 
        on_delete=models.CASCADE, 
        related_name='harvest_by_plants'
    )
    notes = models.TextField(
        blank=True, 
        null=True
    )
    est_harvest_quantity = models.IntegerField(
        help_text="Est. harvest quantity",
        validators=[MinValueValidator(0)],
        default=1
    )
    harvest_units = models.CharField(
        help_text="Harvest units",
        max_length=20,
        choices=YieldHarvestUnits.YIELD_HARVEST_UNITS,  
        default='Item'
    )
    percent_ticket_purchase = models.FloatField(
        help_text="Percentage of tickets that will purchase this plant",
        validators=[MinValueValidator(0.00), MaxValueValidator(100.00)],
        default=50.00
    )
    
    def __str__(self):
        return f"{self.upick_configuration.name} - {self.plant.name} - {self.harvest_units}"
    
    class Meta:
        verbose_name = "Upick Est. Plant Harvest"
        verbose_name_plural = "Upick Est. Plant Harvests"

# this table is used to record the days of the week that the upick will be held
class UpickDay(models.Model):
    DAY_OF_WEEK = [
        ('MONDAY', 'Monday'),
        ('TUESDAY', 'Tuesday'),
        ('WEDNESDAY', 'Wednesday'),
        ('THURSDAY', 'Thursday'),
        ('FRIDAY', 'Friday'),
        ('SATURDAY', 'Saturday'),
        ('SUNDAY', 'Sunday')
    ]
    upick_configuration = models.ForeignKey(UpickPlannerParent, on_delete=models.CASCADE, related_name='pick_days')
    day = models.CharField(max_length=10, choices=DAY_OF_WEEK)
    notes = models.TextField(blank=True, null=True)
    num_picks = models.IntegerField(
        help_text="Number of picks per day",
        validators=[MinValueValidator(1)],
        default=3
    )
    num_hours_per_pick = models.IntegerField(
        help_text="Number of hours per pick",
        validators=[MinValueValidator(1)],
        default=1
    )
    start_time_of_day = models.TimeField(
        help_text="Start time of day for picks",
        blank=True,
        null=True
    )
    end_time_of_day = models.TimeField(
        help_text="End time of day for picks",
        blank=True,
        null=True
    )
    
    def __str__(self):
        return f"{self.upick_configuration.name} - {self.day} - {self.num_picks} picks"
    
    class Meta:
        verbose_name = "Upick Day"
        verbose_name_plural = "Upick Days"

# this table is used to record the season passes that will be sold
class UpickSeasonPass(models.Model):
    upick_configuration = models.ForeignKey(UpickPlannerParent, on_delete=models.CASCADE, related_name='season_passes')
    # pass type: example "All Access Family, All Access Individual, etc"
    pass_type = models.CharField(
        max_length=100, 
        help_text="Type of season pass"
    )
    notes = models.TextField(
        blank=True, 
        null=True
    )
    price = models.FloatField(
        help_text="Price of the season pass",
        validators=[MinValueValidator(0.00)],
        default=25.00
    )
    weekday_only = models.BooleanField(
        help_text="Weekday only picks",
        default=False
    )
    max_num_people = models.IntegerField(
        help_text="Maximum number of people the season pass includes",
        validators=[MinValueValidator(1)],
        default=1
    )
    quantity_available = models.IntegerField(
        help_text="Quantity available",
        validators=[MinValueValidator(0)],
        default=10
    )

    percent_passes_used_zero = models.FloatField(
        help_text="Percentage of season passes used",
        validators=[MinValueValidator(0.00), MaxValueValidator(100.00)],
        default=25.00
    )
    percent_passes_used_once = models.FloatField(
        help_text="Percentage of season passes used",
        validators=[MinValueValidator(0.00), MaxValueValidator(100.00)],
        default=25.00
    )
    percent_passes_used_twice = models.FloatField(
        help_text="Percentage of season passes used",
        validators=[MinValueValidator(0.00), MaxValueValidator(100.00)],
        default=15.00
    )
    percent_passes_used_three_or_more_times = models.FloatField(
        help_text="Percentage of season passes used",
        validators=[MinValueValidator(0.00), MaxValueValidator(100.00)],
        default=35.00
    )
    # this number will be used for the number of picks that >3 times a pass is used
    average_num_picks_per_pass = models.IntegerField(
        help_text="Average number of picks per season pass",
        validators=[MinValueValidator(0)],
        default=5
    )
    
    def __str__(self):
        return f"{self.upick_configuration.name} - {self.pass_type} - ${self.price} - {self.max_num_people} people - {self.weekday_only} weekday only"
    
    class Meta:
        verbose_name = "Upick Season Pass"
        verbose_name_plural = "Upick Season Passes"
