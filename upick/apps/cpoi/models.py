from django.db import models
from django.contrib.auth.models import Group
from django.core.validators import MinValueValidator


class PlantCategory(models.Model):
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this category belongs to'
    )
    name = models.CharField(
        max_length=100,
        help_text="Category name (e.g., Flowering/Fruiting Crops, Root Crops)"
    )
    description = models.TextField(
        blank=True,
        help_text="Description of this plant category"
    )
    cpoi_notes = models.TextField(
        blank=True,
        help_text="CPOI notes for this plant category"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = "Plant Category"
        verbose_name_plural = "Plant Categories"
        unique_together = ['name', 'group']

    def __str__(self):
        return self.name


class PlantType(models.Model):
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this plant type belongs to'
    )
    name = models.CharField(
        max_length=100,
        help_text="Plant type name (e.g., Sunflower, Zinnia, Corn)"
    )
    category = models.ForeignKey(
        PlantCategory,
        on_delete=models.CASCADE,
        related_name='plant_types',
        help_text="Category this plant belongs to"
    )
    description = models.TextField(
        blank=True,
        help_text="Description of this plant type"
    )
    is_annual = models.BooleanField(
        default=True,
        help_text="Is this an annual plant?"
    )
    cpoi_notes = models.TextField(
        blank=True,
        help_text="CPOI notes for this plant type"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['category', 'name']
        verbose_name = "Plant Type"
        verbose_name_plural = "Plant Types"
        unique_together = ['name', 'group']

    def __str__(self):
        return f"{self.name} ({self.category.name})"


class CriticalPointInfluence(models.Model):
    MONTH_CHOICES = [
        (1, 'January'),
        (2, 'February'),
        (3, 'March'),
        (4, 'April'),
        (5, 'May'),
        (6, 'June'),
        (7, 'July'),
        (8, 'August'),
        (9, 'September'),
        (10, 'October'),
        (11, 'November'),
        (12, 'December'),
    ]
    
    TIMING_TYPE_CHOICES = [
        ('DAYS', 'Days from reference point (Annual)'),
        ('CALENDAR', 'Calendar-based (Perennial)'),
    ]
    
    plant_type = models.ForeignKey(
        PlantType,
        on_delete=models.CASCADE,
        related_name='critical_points',
        help_text="Plant type this CPOI applies to"
    )
    name = models.CharField(
        max_length=200,
        help_text="Name of the critical point (e.g., Germination & Early Seedling)"
    )
    timing_type = models.CharField(
        max_length=20,
        choices=TIMING_TYPE_CHOICES,
        default='DAYS',
        help_text="Type of timing: days-based for annuals or calendar-based for perennials"
    )
    timing_days_low = models.IntegerField(
        validators=[MinValueValidator(0)],
        null=True,
        blank=True,
        help_text="Start of timing window (days from planting/transplant) - for annuals"
    )
    timing_days_high = models.IntegerField(
        validators=[MinValueValidator(0)],
        null=True,
        blank=True,
        help_text="End of timing window (days from planting/transplant) - for annuals"
    )
    timing_month_start = models.IntegerField(
        choices=MONTH_CHOICES,
        null=True,
        blank=True,
        help_text="Start month for calendar-based timing - for perennials"
    )
    timing_month_end = models.IntegerField(
        choices=MONTH_CHOICES,
        null=True,
        blank=True,
        help_text="End month for calendar-based timing - for perennials"
    )
    timing_reference = models.CharField(
        max_length=100,
        default="from planting",
        help_text="Reference point for timing (e.g., 'from planting', 'early April', 'late May')"
    )
    critical_minerals = models.TextField(
        help_text="List of critical minerals for this stage (comma-separated or formatted)"
    )
    purpose = models.TextField(
        help_text="Purpose/function of these minerals at this stage"
    )
    notes = models.TextField(
        blank=True,
        help_text="Additional notes about this critical point"
    )
    order = models.IntegerField(
        default=0,
        help_text="Display order for this CPOI"
    )
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this CPOI belongs to'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['plant_type', 'order', 'timing_days_low']
        verbose_name = "Critical Point of Influence"
        verbose_name_plural = "Critical Points of Influence"

    def __str__(self):
        return f"{self.plant_type.name} - {self.name}"

    def timing_display(self):
        if self.timing_type == 'CALENDAR':
            if self.timing_month_start and self.timing_month_end:
                if self.timing_month_start == self.timing_month_end:
                    return f"{self.get_timing_month_start_display()} - {self.timing_reference}"
                return f"{self.get_timing_month_start_display()} - {self.get_timing_month_end_display()}"
            return self.timing_reference
        else:
            if self.timing_days_low == 0 and self.timing_days_high == 0:
                return self.timing_reference
            elif self.timing_days_low == self.timing_days_high:
                return f"{self.timing_days_low} days {self.timing_reference}"
            return f"{self.timing_days_low}-{self.timing_days_high} days {self.timing_reference}"


class GrowthPhase(models.Model):
    PHASE_CHOICES = [
        ('VEGETATIVE', 'Vegetative (Expansive)'),
        ('REPRODUCTIVE', 'Reproductive (Concentrated)'),
    ]
    
    name = models.CharField(
        max_length=100,
        help_text="Name of the growth phase"
    )
    phase_type = models.CharField(
        max_length=20,
        choices=PHASE_CHOICES,
        default='VEGETATIVE',
        help_text="Type of energy phase"
    )
    description = models.TextField(
        help_text="Description of this growth phase"
    )
    key_minerals = models.TextField(
        help_text="Key minerals for this phase"
    )
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this growth phase belongs to'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = "Growth Phase"
        verbose_name_plural = "Growth Phases"

    def __str__(self):
        return f"{self.name} ({self.get_phase_type_display()})"


class PlantHealthLevel(models.Model):
    level = models.IntegerField(
        unique=True,
        validators=[MinValueValidator(1)],
        help_text="Health level number (1-4)"
    )
    name = models.CharField(
        max_length=200,
        help_text="Name of the health level"
    )
    description = models.TextField(
        help_text="Description of what this level achieves"
    )
    mineral_requirements = models.TextField(
        help_text="Required minerals for this level"
    )
    resistance_benefits = models.TextField(
        help_text="Disease/pest resistance benefits at this level"
    )
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this health level belongs to'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['level']
        verbose_name = "Plant Health Level"
        verbose_name_plural = "Plant Health Levels"

    def __str__(self):
        return f"Level {self.level}: {self.name}"


class MineralInteraction(models.Model):
    INTERACTION_CHOICES = [
        ('SYNERGY', 'Synergistic'),
        ('ANTAGONISM', 'Antagonistic'),
    ]
    
    name = models.CharField(
        max_length=200,
        help_text="Name/title of this interaction"
    )
    interaction_type = models.CharField(
        max_length=20,
        choices=INTERACTION_CHOICES,
        help_text="Type of interaction"
    )
    minerals_involved = models.CharField(
        max_length=200,
        help_text="Minerals involved in this interaction"
    )
    description = models.TextField(
        help_text="Description of the interaction and its effects"
    )
    timing_considerations = models.TextField(
        blank=True,
        help_text="When to apply/avoid based on this interaction"
    )
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this interaction belongs to'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['interaction_type', 'name']
        verbose_name = "Mineral Interaction"
        verbose_name_plural = "Mineral Interactions"

    def __str__(self):
        return f"{self.name} ({self.get_interaction_type_display()})"


class ApplicationMethod(models.Model):
    METHOD_CHOICES = [
        ('SEED_TREATMENT', 'Seed Treatment'),
        ('FOLIAR', 'Foliar Application'),
        ('SOIL', 'Soil Application'),
        ('IRRIGATION', 'Through Irrigation'),
    ]
    
    name = models.CharField(
        max_length=100,
        help_text="Name of the application method"
    )
    method_type = models.CharField(
        max_length=20,
        choices=METHOD_CHOICES,
        help_text="Type of application method"
    )
    description = models.TextField(
        help_text="Description of this application method"
    )
    timing_notes = models.TextField(
        blank=True,
        help_text="When to use this method"
    )
    application_rate = models.TextField(
        blank=True,
        help_text="Typical application rates"
    )
    priority = models.IntegerField(
        default=0,
        help_text="Priority/ranking of this method (1=highest)"
    )
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this application method belongs to'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['priority', 'name']
        verbose_name = "Application Method"
        verbose_name_plural = "Application Methods"

    def __str__(self):
        return f"{self.name} ({self.get_method_type_display()})"
