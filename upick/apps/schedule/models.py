from django.db import models
from django.contrib.auth.models import Group
from apps.plants.models import Variety
from apps.plants.models import Plant
from apps.planning.models import SeedInventory
from datetime import timedelta
from apps.produceplanner.models import ProducePlanOverview
from django.core.exceptions import ValidationError
from apps.perennialplants.models import PerennialPlant

# Create your models here.

class GardenBed(models.Model):
    name = models.CharField(max_length=100)
    group = models.ForeignKey(
       Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this garden bed belongs to'
    )
    width_feet = models.DecimalField(
        max_digits=5, 
        decimal_places=2,
        help_text='Width of the garden bed in feet'
    )
    length_feet = models.DecimalField(
        max_digits=5, 
        decimal_places=2,
        help_text='Length of the garden bed in feet'
    )
    description = models.TextField(blank=True)
    year = models.IntegerField(
        null=True,
        blank=True,
        help_text='The year this garden bed is being used')
    number_rows = models.IntegerField(
        null=True,
        blank=True,
        default=1,
        help_text='Number of rows in the garden bed')
    # length of bed needed for all associated schedules
    calculated_bed_length = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=0,
        help_text='Calculated length (feet) of the garden bed based on number of rows')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.width_feet}' x {self.length_feet}')"

    class Meta:
        ordering = ['name']


class PlantingSchedule(models.Model):
    group = models.ForeignKey(
       Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this planting schedule belongs to'
    )
    garden_bed = models.ForeignKey(
        GardenBed, 
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The garden bed this planting schedule belongs to'
    )
    variety = models.ForeignKey(
        Variety, 
        null=True, 
        blank=True, 
        on_delete=models.CASCADE,
        help_text='The variety this planting schedule belongs to'
    )
    produce_plan = models.ForeignKey(
        ProducePlanOverview,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The produce plan this planting schedule belongs to'
    )
    # calculated length needed for this schedule
    calculated_bed_length = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=0,
        help_text='Calculated length (feet) of the garden bed based on number of rows'
    )
    seed_inventory = models.ForeignKey(
        SeedInventory, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        help_text='The seed inventory this planting schedule belongs to'
    )
    manual_dates = models.BooleanField(
        default=False,
        help_text='Set this to True if the dates are manually set'
    )
    inside_planting_date = models.DateField(
        null=True, 
        blank=True, 
        help_text="Date when the seed will be planted inside."
    )
    # quantity_to_start is the number of plants to start indoors
    quantity = models.IntegerField(
        default=1,
        help_text="Number of seeds or plants"
    )
    quantity_to_plant = models.IntegerField(
        default=1,
        help_text="Number of plants to plant outside the garden"
    )
    rows = models.IntegerField(
        default=1,
        help_text="Number of rows to plant in the bed"
    )
    notes = models.TextField(blank=True)
    location_notes = models.TextField(
        blank=True, 
        help_text="Description of where in the bed this will be planted"
    )
    status = models.CharField(
        max_length=20,
        choices=[
            ('PLANNED', 'Planned'),
            ('PLANTED', 'Planted Inside'),
            ('PLANTED_OUTSIDE', 'Planted Outside'),
            ('HARVESTED', 'Harvested'),
            ('FAILED', 'Failed')
        ],
        default='PLANNED'
    )
    outside_planting_date = models.DateField(
        null=True, 
        blank=True, 
        help_text="Date when the seed/plant will be planted outside the garden"
    )
    harvest_date = models.DateField(
        null=True, 
        blank=True, 
        help_text="Date when the plant will be harvested"
    )
    succession_planting_needed = models.BooleanField(
        default=False, 
        help_text="Does this plant need succession planting?"
    )
    succession_group = models.IntegerField(
        default=1, 
        help_text="Group number for succession planting"
    )
    
    # Position in bed (optional)
    x_position = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        null=True, 
        blank=True
    )
    y_position = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        null=True, 
        blank=True
    )

    # functions needed to show on reminders page
    def class_type(self):
        return "plantingschedule"
    
    # use this name so it does not conflict with model 'title' field
    def title_reminder(self):
        if self.status == 'PLANNED' and self.variety.variety_planting_method == 'DIRECT':
            title = self.variety.variety_name
            return f"Plant Outside :: {title}"
        elif self.status == 'PLANNED' and self.variety.variety_planting_method == 'TRANSPLANT':
            title = self.variety.variety_name
            return f"Plant Inside :: {title}"
        elif self.status == 'PLANTED':
            title = self.variety.variety_name
            return f"Plant Outside :: {title}"
        elif self.status == 'PLANTED_OUTSIDE':
            title = self.variety.variety_name
            return f"Plant Harvest :: {title}"
        else:
            title = self.variety.variety_name
            return f"Plant :: {title}"
    
    def completed(self):
        return self.status not in ['PLANNED', 'PLANTED', 'PLANTED_OUTSIDE', 'HARVESTED', 'FAILED']
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        if self.variety.variety_name:
            vname = self.variety.variety_name
        else:
            vname = "variety not specified"
        if self.variety.variety_plant.name:
            plant_name = self.variety.variety_plant.name
        else:
            plant_name = "plant not specified"
        if self.produce_plan.name:
            produce_name = self.produce_plan.name
        else:
            produce_name = "produce plan not specified"
        
        return f"{plant_name} -- {vname} in Plan :: {produce_name}"

    def calculate_bed_length(self):
        """Calculate the length of bed needed in feet based on plant spacing and number of plants/rows"""
        # First check if variety has spacing defined
        if self.variety.variety_spacing_between_plants:
            spacing = self.variety.variety_spacing_between_plants
        # If not, use the plant's spacing
        elif self.variety.variety_plant and self.variety.variety_plant.spacing_between_plants:
            spacing = self.variety.variety_plant.spacing_between_plants
        else:
            return None
            
        # Convert plant spacing from inches to feet
        spacing_in_feet = spacing / 12.0
        
        # Calculate length needed for one row
        plants_per_row = self.quantity / self.rows
        length_per_row = plants_per_row * spacing_in_feet
        
        # Return the length (rounded up to nearest 0.5 foot)
        return round(length_per_row * 2) / 2

    def calculate_dates_from_harvest(self, target_harvest_date):
        """Calculate planting dates working backwards from target harvest date"""
        # First check if variety has days_to_maturity defined
        if self.variety.variety_days_to_maturity:
            dtm = self.variety.variety_days_to_maturity
        # If not, use the plant's days_to_maturity
        elif self.variety.variety_plant and self.variety.variety_plant.days_to_maturity:
            dtm = self.variety.variety_plant.days_to_maturity
        else:
            dtm = 40 #default
            
        # First check if variety has planting method defined
        if self.variety.variety_planting_method:
            planting_method = self.variety.variety_planting_method
        # If not, use the plant's planting method
        elif self.variety.variety_plant:
            planting_method = self.variety.variety_plant.planting_method
        else:
            planting_method = 'DIRECT'
            
        if planting_method == 'TRANSPLANT':
            # First check if variety has days_from_seed_to_transplant defined
            if self.variety.variety_days_from_seed_to_transplant:
                stt = self.variety.variety_days_from_seed_to_transplant
            # If not, use the plant's days_from_seed_to_transplant
            elif self.variety.variety_plant and self.variety.variety_plant.days_from_seed_to_transplant:
                stt = self.variety.variety_plant.days_from_seed_to_transplant
            else:
                stt = 30 #default
                
            # Calculate outside planting date
            outside_date = target_harvest_date - timedelta(days=dtm)
            # Calculate inside planting date
            inside_date = outside_date - timedelta(days=stt)
            
            return {
                'inside_planting_date': inside_date,
                'outside_planting_date': outside_date,
                'harvest_date': target_harvest_date
            }
        else:  # DIRECT
            # Calculate outside planting date
            outside_date = target_harvest_date - timedelta(days=dtm)
            
            return {
                'inside_planting_date': None,
                'outside_planting_date': outside_date,
                'harvest_date': target_harvest_date
            }


# Soil amendment schedule will define an application of soil amendment for a given plant in a PlantingSchedule
#  There will be only one entry for each plant in a planting schedule, not per variety

# list all of the various types of soil amendments
class PredefinedAmendmentClass(models.Model):
    name = models.CharField(max_length=100, unique=True)
    effective_days = models.IntegerField(default=0, help_text='Number of days before the soil amendment is effective')

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class PredefinedGrowthStage(models.Model):
    group = models.ForeignKey(
       Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this growth stage belongs to'
    )
    annual_plant = models.ForeignKey(
        Plant,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='Annual plant this growth stage applies to'
    )
    perennial_plant = models.ForeignKey(
        PerennialPlant,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='Perennial plant this growth stage applies to'
    )
    code = models.CharField(
        max_length=20,
        help_text='Short stage code (e.g., V6, R1, Feekes 6)'
    )
    name = models.CharField(
        max_length=100,
        help_text='Growth stage name/label'
    )
    order = models.IntegerField(
        default=0,
        help_text='Sort order'
    )
    retired = models.BooleanField(
        default=False,
        help_text='Flag to indicate if this growth stage is retired, no longer used'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = (('group', 'annual_plant', 'perennial_plant', 'code'),)
        ordering = ['order', 'code']

    def clean(self):
        super().clean()
        if self.annual_plant and self.perennial_plant:
            raise ValidationError({'annual_plant': 'Choose either an annual plant or a perennial plant, not both.'})
        if self.annual_plant and self.group and self.annual_plant.group_id != self.group_id:
            raise ValidationError({'annual_plant': 'Annual plant must belong to the same group as the growth stage.'})
        if self.perennial_plant and self.group and self.perennial_plant.group_id != self.group_id:
            raise ValidationError({'perennial_plant': 'Perennial plant must belong to the same group as the growth stage.'})

    def __str__(self):
        crop_label = None
        if self.annual_plant:
            crop_label = self.annual_plant.name
        elif self.perennial_plant:
            crop_label = self.perennial_plant.name

        if crop_label:
            return f"{crop_label} - {self.code} ({self.name})"
        return f"{self.code} ({self.name})"


# this record is like 'corn', 'tomato', 'strawberry', etc
class IndustryPlantProfile(models.Model):
    PLANT_KIND_CHOICES = [
        ('GENERIC', 'Generic'),
        ('ANNUAL', 'Annual'),
        ('PERENNIAL', 'Perennial'),
    ]

    name = models.CharField(max_length=120)
    plant_kind = models.CharField(max_length=12, choices=PLANT_KIND_CHOICES, default='ANNUAL')

    class Meta:
        unique_together = (('plant_kind', 'name'),)
        ordering = ['plant_kind', 'name']

    def __str__(self):
        return f"{self.get_plant_kind_display()}: {self.name}"


class IndustryGrowthStage(models.Model):
    plant_profile = models.ForeignKey(
        IndustryPlantProfile,
        on_delete=models.CASCADE,
        related_name='stages'
    )
    code = models.CharField(max_length=20)
    name = models.CharField(max_length=100)
    order = models.IntegerField(default=0)

    class Meta:
        unique_together = (('plant_profile', 'code'),)
        ordering = ['plant_profile', 'order', 'code']

    def __str__(self):
        return f"{self.plant_profile.name} - {self.code} ({self.name})"


# this is like gypsum, lime, compost, etc
class SoilAmendmentType(models.Model):
    group = models.ForeignKey(
       Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this soil amendment type belongs to'
    )
    name = models.CharField(
        max_length=100,
        help_text='The soil amendment type name'
    )
    effective_days = models.IntegerField(default=0, help_text='Number of days before the soil amendment is effective')
    amendment_source = models.CharField(
        max_length=100,
        default='',
        blank=True,
        null=True,
        help_text='The source of the soil amendment'
    )
    retired = models.BooleanField(
        default=False,
        help_text='Flag to indicate if this amendment type is retired, no longer used'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = (('group', 'name'),)
        ordering = ['name']

    def __str__(self):
        return self.name

class SoilAmendmentSchedule(models.Model):
    SCHEDULE_TYPE_CHOICES = [
        ('GROWTH_STAGE', 'Growth Stage'),
        ('CALCULATED_DATE', 'Calculated Date'),
    ]

    group = models.ForeignKey(
       Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this planting schedule belongs to'
    )
    produce_plan = models.ForeignKey(
        ProducePlanOverview,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The produce plan this soil amendment schedule belongs to'
    )
    plant_schedule = models.ForeignKey(
        PlantingSchedule,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The planting schedule this soil amendment schedule belongs to'
    )

    schedule_type = models.CharField(
        max_length=20,
        choices=SCHEDULE_TYPE_CHOICES,
        default='GROWTH_STAGE',
        help_text='Type of schedule: Growth Stage or Calculated Date'
    )
    amendment_type = models.ForeignKey(
        SoilAmendmentType,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        help_text='The type of soil amendment'
    )
    applied = models.BooleanField(
        default=False,
        help_text='Flag used for reminder'
    )

    # the following field is only used when schedule_type is GROWTH_STAGE
    growth_stage = models.ForeignKey(
        PredefinedGrowthStage,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        help_text='Growth stage for application timing'
    )

    # the following two fields are only used when schedule_type is CALCULATED_DATE
    peak_need_from_planting_day_low = models.IntegerField(
        default=0,
        help_text="Number of days after planting when peak ammendment need occurs (low end)"
    )
    peak_need_from_planting_day_high = models.IntegerField(
        default=0,
        help_text="Number of days after planting when peak ammendment need occurs (high end)"
    )
    
    # functions needed to show on reminders page
    def class_type(self):
        return "amendmentschedule"

    class Meta:
        verbose_name = 'Soil Amendment Schedule'
        verbose_name_plural = 'Soil Amendment Schedules'

    def __str__(self):
        plant_name = None
        if self.plant and self.plant.group:
            plant_name = self.plant.name
        if not plant_name:
            plant_name = 'Plant not specified'
        amendment_label = self.amendment_type.name if self.amendment_type else 'Amendment not specified'
        return f"{plant_name} - {amendment_label}"

    def average_peak_need_from_planting_day(self):
        return (self.peak_need_from_planting_day_low + self.peak_need_from_planting_day_high) / 2

    def apply_date(self):
        if self.schedule_type == 'GROWTH_STAGE':
            return None
        if self.schedule_type == 'CALCULATED_DATE':
            effective_days = self.amendment_type.effective_days
            planting_date = None
            if self.plant_schedule and self.plant_schedule.inside_planting_date:
                planting_date = self.plant_schedule.inside_planting_date
            if self.plant_schedule and self.plant_schedule.outside_planting_date:
                planting_date = self.plant_schedule.outside_planting_date
            if planting_date:
                return planting_date + timedelta(days=self.peak_need_from_planting_day_low - effective_days)
            return None

    # use this name so it does not conflict with model 'title' field
    def title_reminder(self):
        return f"Apply Soil Amendment :: {self.plant_schedule.variety.variety_plant.name} -- {self.amendment_type.name}"

class TodoList(models.Model):
    """Model representing a collection of related tasks"""
    title = models.CharField(
        max_length=200,
        help_text='Title of the list'
    )
    description = models.TextField(
        blank=True,
        help_text='Description of the list'
    )
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this list belongs to'
    )

    # the system will create todo lists mainly from the planting schedule logic
    # the user can delete them, but cannot add to them.
    created_by_system = models.BooleanField(
        default=False,
        help_text='Created by system',
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.title
    
    def get_completion_percentage(self):
        """Calculate the percentage of completed tasks in this list"""
        total_tasks = TodoTask.objects.filter(task=self).count()
        if total_tasks == 0:
            return 0
        completed_tasks = total_tasks.objects.filter(task=self, status='COMPLETED').count()
        return int((completed_tasks / total_tasks) * 100)
    
    class Meta:
        verbose_name = "Todo List"
        verbose_name_plural = "Todo Lists"
        ordering = ['title']


class TodoTask(models.Model):
    """Model representing a single task to be completed"""
    PRIORITY_CHOICES = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
    ]
    
    STATUS_CHOICES = [
        ('TODO', 'To Do'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]
     
    title = models.CharField(
        max_length=200,
        help_text='Title of the task'
    )
    tasklist = models.ForeignKey(
        TodoList, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        help_text='The list this task belongs to'
    )
    # the system will create todo tasks mainly from the planting schedule logic
    # the user can delete them, but cannot add to them.
    created_by_system = models.BooleanField(
        default=False,
        help_text='Created by system',
        null=True,
        blank=True
    )
    description = models.TextField(
        blank=True,
        help_text='Description of the task'
    )
    due_date = models.DateField(
        null=True, 
        blank=True,
        help_text='Due date of the task'
    )
    priority = models.CharField(
        max_length=10, 
        choices=PRIORITY_CHOICES, 
        default='MEDIUM',
        help_text='Priority of the task'
    )
    status = models.CharField(
        max_length=15, 
        choices=STATUS_CHOICES, 
        default='TODO',
        help_text='Status of the task'
    )
    garden_bed = models.ForeignKey(
        GardenBed, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='todo_tasks',
        help_text='The garden bed this task is associated with'
    )
    planting_schedule = models.ForeignKey(
        PlantingSchedule, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='todo_tasks',
        help_text='The planting schedule this task is associated with'
    )
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this task belongs to'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # functions needed to show on reminders page
    def class_type(self):
        return "todotask"
    
    # use this name so it does not conflict with model 'title' field
    def title_reminder(self):
        return f"ToDo :: {self.title}"
    
    def notes(self):
        return self.description

    def completed(self):
        return self.status not in ['TODO', 'IN_PROGRESS']

    def __str__(self):
        return self.title
    
    class Meta:
        verbose_name = "Todo Task"
        verbose_name_plural = "Todo Tasks"
        ordering = ['due_date', 'priority']

