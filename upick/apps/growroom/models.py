from django.db import models
from django.contrib.auth.models import Group
from django.core.validators import MinValueValidator, MaxValueValidator
from django.urls import reverse
from apps.common.models import ProductUnits
from apps.plants.models import Variety
from apps.planning.models import Supplier
from decimal import Decimal
from datetime import datetime, date


class IngredientCategory(models.TextChoices):
    BASE_MIX = 'BASE_MIX', 'Base Mix'
    MINERAL = 'MINERAL', 'Mineral Amendment'
    MICRO_NUTRIENT = 'MICRO_NUTRIENT', 'Micro-Nutrient'
    INOCULANT = 'INOCULANT', 'Biological Inoculant'
    FERTILIZER = 'FERTILIZER', 'Fertilizer'
    OTHER = 'OTHER', 'Other'


class SoilMixIngredient(models.Model):
    """
    Individual ingredients used in soilless mix recipes.
    Examples: peat moss, coco coir, perlite, vermiculite, rock dust, etc.
    """
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        help_text='The group this ingredient belongs to'
    )
    name = models.CharField(
        max_length=100,
        help_text="Name of the ingredient (e.g., Peat Moss, Perlite)"
    )
    category = models.CharField(
        max_length=20,
        choices=IngredientCategory.choices,
        default=IngredientCategory.BASE_MIX,
        help_text="Category of ingredient"
    )
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='growroom_ingredients',
        help_text="Supplier for this ingredient"
    )
    package_size = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=1,
        help_text="Size of the package"
    )
    package_unit = models.CharField(
        choices=ProductUnits.choices,
        default=ProductUnits.POUND,
        max_length=20,
        help_text="Unit of measurement for package"
    )
    price_per_package = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Cost per package"
    )
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Description and notes about this ingredient"
    )
    npk_nitrogen = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Nitrogen (N) percentage if applicable"
    )
    npk_phosphorus = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Phosphorus (P) percentage if applicable"
    )
    npk_potassium = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Potassium (K) percentage if applicable"
    )
    retired = models.BooleanField(
        default=False,
        help_text="Mark as retired if no longer using"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['category', 'name']
        verbose_name = "Soil Mix Ingredient"
        verbose_name_plural = "Soil Mix Ingredients"
        unique_together = ['group', 'name']

    def __str__(self):
        return f"{self.name} ({self.get_category_display()})"

    def get_absolute_url(self):
        return reverse('growroom:ingredient_detail', kwargs={'pk': self.pk})

    @property
    def price_per_unit(self):
        if self.package_size > 0:
            return self.price_per_package / self.package_size
        return Decimal('0')


class SoilMixRecipe(models.Model):
    """
    Recipes for creating soilless potting mixes.
    Combines base mix, minerals, and micro-nutrients.
    """
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        help_text='The group this recipe belongs to'
    )
    name = models.CharField(
        max_length=100,
        help_text="Name of the recipe (e.g., Standard Seedling Mix)"
    )
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Description and purpose of this mix"
    )
    batch_volume = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=1,
        help_text="Volume this recipe makes"
    )
    batch_unit = models.CharField(
        choices=ProductUnits.choices,
        default=ProductUnits.GALLON,
        max_length=20,
        help_text="Unit for batch volume (typically gallons or cubic feet)"
    )
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Mixing instructions and tips"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Is this recipe currently in use?"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = "Soil Mix Recipe"
        verbose_name_plural = "Soil Mix Recipes"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('growroom:recipe_detail', kwargs={'pk': self.pk})

    @property
    def total_cost_per_batch(self):
        """Calculate total cost for one batch of this recipe"""
        total = Decimal('0')
        for item in self.items.all():
            total += item.cost
        return total


class SoilMixRecipeItem(models.Model):
    """
    Individual ingredients and their quantities in a recipe.
    """
    recipe = models.ForeignKey(
        SoilMixRecipe,
        on_delete=models.CASCADE,
        related_name='items'
    )
    ingredient = models.ForeignKey(
        SoilMixIngredient,
        on_delete=models.CASCADE,
        related_name='recipe_items'
    )
    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Amount of this ingredient"
    )
    quantity_unit = models.CharField(
        choices=ProductUnits.choices,
        default=ProductUnits.CUP,
        max_length=20,
        help_text="Unit of measurement"
    )
    notes = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        help_text="Special instructions for this ingredient"
    )

    class Meta:
        ordering = ['ingredient__category', 'ingredient__name']
        verbose_name = "Recipe Ingredient"
        verbose_name_plural = "Recipe Ingredients"
        unique_together = ['recipe', 'ingredient']

    def __str__(self):
        return f"{self.ingredient.name} - {self.quantity} {self.get_quantity_unit_display()}"

    @property
    def cost(self):
        """Estimate cost based on ingredient price"""
        return self.quantity * self.ingredient.price_per_unit


class TrayType(models.Model):
    """
    Different types of seed starting trays/containers.
    """
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        help_text='The group this tray type belongs to'
    )
    name = models.CharField(
        max_length=100,
        help_text="Name/identifier for this tray type (e.g., 72-Cell Tray)"
    )
    cell_count = models.PositiveIntegerField(
        help_text="Number of cells/spaces in this tray"
    )
    length_inches = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Length in inches"
    )
    width_inches = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Width in inches"
    )
    depth_inches = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Cell depth in inches"
    )
    cell_volume_cubic_inches = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Volume per cell in cubic inches"
    )
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='tray_types',
        help_text="Supplier for these trays"
    )
    price_per_tray = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0,
        help_text="Cost per tray"
    )
    reusable = models.BooleanField(
        default=True,
        help_text="Can this tray be reused?"
    )
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Additional notes about this tray type"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Is this tray type currently in use?"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['cell_count', 'name']
        verbose_name = "Tray Type"
        verbose_name_plural = "Tray Types"

    def __str__(self):
        return f"{self.name} ({self.cell_count} cells)"

    def get_absolute_url(self):
        return reverse('growroom:tray_type_detail', kwargs={'pk': self.pk})


class TrayInventory(models.Model):
    """
    Track inventory of trays on hand.
    """
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        help_text='The group this inventory belongs to'
    )
    tray_type = models.ForeignKey(
        TrayType,
        on_delete=models.CASCADE,
        related_name='inventory'
    )
    quantity_on_hand = models.PositiveIntegerField(
        default=0,
        help_text="Number of trays available"
    )
    quantity_in_use = models.PositiveIntegerField(
        default=0,
        help_text="Number of trays currently in use"
    )
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Notes about condition, location, etc."
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['tray_type__name']
        verbose_name = "Tray Inventory"
        verbose_name_plural = "Tray Inventories"
        unique_together = ['group', 'tray_type']

    def __str__(self):
        return f"{self.tray_type.name}: {self.quantity_on_hand} available, {self.quantity_in_use} in use"

    @property
    def total_trays(self):
        return self.quantity_on_hand + self.quantity_in_use


class GrowRoomZone(models.Model):
    """
    Different zones/areas in the grow room with different conditions.
    E.g., germination chamber, seedling area, hardening off area.
    """
    ZONE_TYPE_CHOICES = [
        ('GERMINATION', 'Germination Chamber'),
        ('SEEDLING', 'Seedling Growth Area'),
        ('HARDENING', 'Hardening Off Area'),
        ('PROPAGATION', 'Propagation Area'),
        ('STORAGE', 'Storage Area'),
        ('OTHER', 'Other'),
    ]

    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        help_text='The group this zone belongs to'
    )
    name = models.CharField(
        max_length=100,
        help_text="Name of this zone (e.g., Heat Mat Station 1)"
    )
    zone_type = models.CharField(
        max_length=20,
        choices=ZONE_TYPE_CHOICES,
        default='SEEDLING',
        help_text="Type of zone"
    )
    tray_capacity = models.PositiveIntegerField(
        default=0,
        help_text="Maximum number of standard trays this zone can hold"
    )
    has_heat_mat = models.BooleanField(
        default=False,
        help_text="Does this zone have bottom heat?"
    )
    has_grow_lights = models.BooleanField(
        default=False,
        help_text="Does this zone have supplemental lighting?"
    )
    target_temp_low = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Target low temperature (°F)"
    )
    target_temp_high = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Target high temperature (°F)"
    )
    target_humidity_low = models.PositiveIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Target low humidity (%)"
    )
    target_humidity_high = models.PositiveIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Target high humidity (%)"
    )
    light_hours_per_day = models.PositiveIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(24)],
        help_text="Hours of light per day"
    )
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Additional notes about this zone"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Is this zone currently in use?"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['zone_type', 'name']
        verbose_name = "Grow Room Zone"
        verbose_name_plural = "Grow Room Zones"

    def __str__(self):
        return f"{self.name} ({self.get_zone_type_display()})"

    def get_absolute_url(self):
        return reverse('growroom:zone_detail', kwargs={'pk': self.pk})


class SeedingPlan(models.Model):
    """
    Planning for what varieties to start and when.
    Links to the planning/scheduling for the season.
    """
    STATUS_CHOICES = [
        ('PLANNED', 'Planned'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]

    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        help_text='The group this seeding plan belongs to'
    )
    year = models.PositiveIntegerField(
        default=datetime.now().year,
        help_text="Growing season year"
    )
    variety = models.ForeignKey(
        Variety,
        on_delete=models.CASCADE,
        related_name='seeding_plans',
        help_text="The plant variety to start"
    )
    target_transplant_date = models.DateField(
        help_text="When plants need to be ready for transplant"
    )
    seeding_date = models.DateField(
        help_text="Calculated or planned seeding date"
    )
    plants_needed = models.PositiveIntegerField(
        help_text="Total number of plants needed"
    )
    seeds_per_cell = models.PositiveIntegerField(
        default=1,
        help_text="Number of seeds to sow per cell"
    )
    expected_germination_rate = models.PositiveIntegerField(
        default=85,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Expected germination percentage"
    )
    tray_type = models.ForeignKey(
        TrayType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='seeding_plans',
        help_text="Preferred tray type for this variety"
    )
    soil_mix_recipe = models.ForeignKey(
        SoilMixRecipe,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='seeding_plans',
        help_text="Soil mix to use"
    )
    grow_zone = models.ForeignKey(
        GrowRoomZone,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='seeding_plans',
        help_text="Grow room zone for these seedlings"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PLANNED',
        help_text="Current status of this seeding plan"
    )
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Special instructions or notes"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['seeding_date', 'variety__variety_name']
        verbose_name = "Seeding Plan"
        verbose_name_plural = "Seeding Plans"

    def __str__(self):
        return f"{self.variety.variety_name} - Seed: {self.seeding_date}"

    def get_absolute_url(self):
        return reverse('growroom:seeding_plan_detail', kwargs={'pk': self.pk})

    @property
    def cells_needed(self):
        """Calculate number of cells needed based on plants needed and germination rate"""
        if self.expected_germination_rate > 0:
            return int((self.plants_needed / (self.expected_germination_rate / 100)) * 1.1)  # 10% buffer
        return self.plants_needed

    @property
    def trays_needed(self):
        """Calculate number of trays needed"""
        if self.tray_type and self.tray_type.cell_count > 0:
            import math
            return math.ceil(self.cells_needed / self.tray_type.cell_count)
        return 0

    @property
    def seeds_needed(self):
        """Calculate total seeds needed"""
        return self.cells_needed * self.seeds_per_cell


class SeedingBatch(models.Model):
    """
    Actual batch of seeds that have been started.
    Tracks the real-world progress of seedlings.
    """
    STATUS_CHOICES = [
        ('SEEDED', 'Seeded'),
        ('GERMINATING', 'Germinating'),
        ('GROWING', 'Growing'),
        ('HARDENING', 'Hardening Off'),
        ('TRANSPLANTED', 'Transplanted'),
        ('FAILED', 'Failed'),
    ]

    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        help_text='The group this batch belongs to'
    )
    seeding_plan = models.ForeignKey(
        SeedingPlan,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='batches',
        help_text="Link to seeding plan if applicable"
    )
    variety = models.ForeignKey(
        Variety,
        on_delete=models.CASCADE,
        related_name='seeding_batches',
        help_text="The plant variety"
    )
    batch_code = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Unique identifier for this batch (e.g., TOM-2024-001)"
    )
    seeding_date = models.DateField(
        help_text="Date seeds were sown"
    )
    tray_type = models.ForeignKey(
        TrayType,
        on_delete=models.SET_NULL,
        null=True,
        related_name='seeding_batches',
        help_text="Tray type used"
    )
    trays_used = models.PositiveIntegerField(
        default=1,
        help_text="Number of trays seeded"
    )
    cells_seeded = models.PositiveIntegerField(
        help_text="Total cells seeded"
    )
    seeds_per_cell = models.PositiveIntegerField(
        default=1,
        help_text="Seeds sown per cell"
    )
    soil_mix_recipe = models.ForeignKey(
        SoilMixRecipe,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='seeding_batches',
        help_text="Soil mix used"
    )
    current_zone = models.ForeignKey(
        GrowRoomZone,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='current_batches',
        help_text="Current location in grow room"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='SEEDED',
        help_text="Current status"
    )
    germination_date = models.DateField(
        null=True,
        blank=True,
        help_text="Date first germination observed"
    )
    germination_count = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Number of cells that germinated"
    )
    transplant_date = models.DateField(
        null=True,
        blank=True,
        help_text="Actual transplant date"
    )
    transplant_count = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Number of plants transplanted"
    )
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Observations and notes"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-seeding_date', 'variety__variety_name']
        verbose_name = "Seeding Batch"
        verbose_name_plural = "Seeding Batches"

    def __str__(self):
        return f"{self.batch_code or self.variety.variety_name} - {self.seeding_date}"

    def get_absolute_url(self):
        return reverse('growroom:batch_detail', kwargs={'pk': self.pk})

    @property
    def germination_rate(self):
        """Calculate actual germination rate"""
        if self.germination_count and self.cells_seeded > 0:
            return round((self.germination_count / self.cells_seeded) * 100, 1)
        return None

    @property
    def days_since_seeding(self):
        """Calculate days since seeding"""
        if self.seeding_date:
            return (date.today() - self.seeding_date).days
        return 0

    def save(self, *args, **kwargs):
        if not self.batch_code:
            # Auto-generate batch code
            prefix = self.variety.variety_name[:3].upper()
            year = self.seeding_date.year if self.seeding_date else datetime.now().year
            count = SeedingBatch.objects.filter(
                group=self.group,
                variety=self.variety,
                seeding_date__year=year
            ).count() + 1
            self.batch_code = f"{prefix}-{year}-{count:03d}"
        super().save(*args, **kwargs)


class SoilMixBatch(models.Model):
    """
    Track batches of soil mix that have been prepared.
    """
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        help_text='The group this batch belongs to'
    )
    recipe = models.ForeignKey(
        SoilMixRecipe,
        on_delete=models.CASCADE,
        related_name='batches',
        help_text="Recipe used"
    )
    batch_date = models.DateField(
        help_text="Date the batch was mixed"
    )
    batches_made = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=1,
        help_text="Number of recipe batches made"
    )
    total_volume = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Total volume produced"
    )
    volume_unit = models.CharField(
        choices=ProductUnits.choices,
        default=ProductUnits.GALLON,
        max_length=20,
        help_text="Unit for volume"
    )
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Notes about this batch"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-batch_date']
        verbose_name = "Soil Mix Batch"
        verbose_name_plural = "Soil Mix Batches"

    def __str__(self):
        return f"{self.recipe.name} - {self.batch_date}"

    @property
    def estimated_cost(self):
        """Calculate estimated cost for this batch"""
        return self.recipe.total_cost_per_batch * self.batches_made


class IngredientInventory(models.Model):
    """
    Track inventory of soil mix ingredients.
    """
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        help_text='The group this inventory belongs to'
    )
    ingredient = models.ForeignKey(
        SoilMixIngredient,
        on_delete=models.CASCADE,
        related_name='inventory'
    )
    quantity_on_hand = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Current quantity on hand"
    )
    reorder_level = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Quantity at which to reorder"
    )
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Storage location, expiration, etc."
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['ingredient__name']
        verbose_name = "Ingredient Inventory"
        verbose_name_plural = "Ingredient Inventories"
        unique_together = ['group', 'ingredient']

    def __str__(self):
        return f"{self.ingredient.name}: {self.quantity_on_hand} {self.ingredient.package_unit}"

    @property
    def needs_reorder(self):
        """Check if inventory is below reorder level"""
        return self.quantity_on_hand <= self.reorder_level


class GrowRoomEquipment(models.Model):
    """
    Track equipment in the grow room.
    """
    EQUIPMENT_TYPE_CHOICES = [
        ('HEAT_MAT', 'Heat Mat'),
        ('THERMOSTAT', 'Thermostat'),
        ('GROW_LIGHT', 'Grow Light'),
        ('LIGHT_TIMER', 'Light Timer'),
        ('FAN', 'Fan'),
        ('HUMIDIFIER', 'Humidifier'),
        ('DEHUMIDIFIER', 'Dehumidifier'),
        ('SHELVING', 'Shelving Unit'),
        ('WATERING', 'Watering System'),
        ('OTHER', 'Other'),
    ]

    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        help_text='The group this equipment belongs to'
    )
    name = models.CharField(
        max_length=100,
        help_text="Name/identifier for this equipment"
    )
    equipment_type = models.CharField(
        max_length=20,
        choices=EQUIPMENT_TYPE_CHOICES,
        help_text="Type of equipment"
    )
    zone = models.ForeignKey(
        GrowRoomZone,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='equipment',
        help_text="Zone where this equipment is located"
    )
    brand = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Manufacturer/brand"
    )
    model_number = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Model number"
    )
    purchase_date = models.DateField(
        null=True,
        blank=True,
        help_text="Date purchased"
    )
    purchase_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Purchase price"
    )
    wattage = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Power consumption in watts"
    )
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Additional details and specs"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Is this equipment currently in use?"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['equipment_type', 'name']
        verbose_name = "Grow Room Equipment"
        verbose_name_plural = "Grow Room Equipment"

    def __str__(self):
        return f"{self.name} ({self.get_equipment_type_display()})"

    def get_absolute_url(self):
        return reverse('growroom:equipment_detail', kwargs={'pk': self.pk})


class WateringSchedule(models.Model):
    """
    Track watering schedules for different zones or batches.
    """
    FREQUENCY_CHOICES = [
        ('DAILY', 'Daily'),
        ('TWICE_DAILY', 'Twice Daily'),
        ('EVERY_OTHER', 'Every Other Day'),
        ('AS_NEEDED', 'As Needed'),
    ]

    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        help_text='The group this schedule belongs to'
    )
    zone = models.ForeignKey(
        GrowRoomZone,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='watering_schedules',
        help_text="Zone this schedule applies to"
    )
    batch = models.ForeignKey(
        SeedingBatch,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='watering_schedules',
        help_text="Specific batch if different from zone default"
    )
    frequency = models.CharField(
        max_length=20,
        choices=FREQUENCY_CHOICES,
        default='DAILY',
        help_text="Watering frequency"
    )
    method = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Watering method (bottom water, misting, etc.)"
    )
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Special instructions"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Is this schedule currently active?"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['zone__name', 'batch__batch_code']
        verbose_name = "Watering Schedule"
        verbose_name_plural = "Watering Schedules"

    def __str__(self):
        target = self.batch.batch_code if self.batch else self.zone.name if self.zone else "General"
        return f"{target} - {self.get_frequency_display()}"
