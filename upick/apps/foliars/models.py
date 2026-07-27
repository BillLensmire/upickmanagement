from django.db import models
from apps.planning.models import Supplier
from django.contrib.auth.models import Group
from apps.common.models import ProductUnits
from apps.common.utils import CONST_SQUARE_FEET_PER_ACRE
from datetime import datetime
import math
from decimal import Decimal
from django.utils import timezone
from apps.reminders.models import RepeatOptions

class WaterMode(models.TextChoices):
    PER_ACRE = 'PER_ACRE', 'Water Per Acre (gallons)'
    USE_APPLICATOR = 'USE_APPLICATOR', 'Use Applicator Capacity'


class ApplicationMode(models.TextChoices):
    FOLIAR = 'FOLIAR', 'Foliar'
    DRENCH = 'DRENCH', 'Drench'
    FOLIAR_DRENCH = 'FOLIAR_DRENCH', 'Foliar or Drench'
    SEED_PRIMING = 'SEED_PRIMING', 'Seed Priming'
    ROOT_INNOCULANT = 'ROOT_INNOCULANT', 'Root Innoculant'

    def get_value(self, key):
        return getattr(self, key)

class ProductType(models.TextChoices):
    LIQUID = 'LIQUID', 'Liquid'
    DRY = 'DRY', 'Dry'

    def get_value(self, key):
        return getattr(self, key)

class FoliarDrenchProduct(models.Model):
    """
    Model to track foliar products available from suppliers
    """
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        help_text='The group this foliar product belongs to'
    )
    retired = models.BooleanField(
        default=False,
        help_text="Indicates if this product has been retired"
    )
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.CASCADE,
        related_name='foliar_products'
    )
    product_name = models.CharField(
        max_length=100,
        help_text="Name of the foliar product"
    )
    product_size = models.DecimalField(
        default=1,
        max_digits=8,
        decimal_places=2,
        help_text="Size of the package"
    )
    product_unit = models.CharField(
        choices=ProductUnits.choices,
        default=ProductUnits.GRAM,
        max_length=20,
        help_text="Unit of measurement (e.g., kg, L)"
    )
    application_mode = models.CharField(
        choices=ApplicationMode.choices,
        default=ApplicationMode.FOLIAR_DRENCH,
        max_length=20,
        help_text="Application mode (e.g., foliar, drench, both)"
    )
    product_type = models.CharField(
        choices=ProductType.choices,
        default=ProductType.LIQUID,
        max_length=20,
        help_text="Type of product (e.g., liquid, dry)"
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        help_text="Price per package"
    )
    url = models.URLField(
        null=True,
        blank=True,
        help_text="Direct URL to product page"
    )
    description = models.TextField(
        null=True,
        blank=True,
        help_text="Description of the product"
    )
    application_rate_notes = models.TextField(
        null=True,
        blank=True,
        help_text="Application rate notes of the product"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.product_name} from {self.supplier.name} ({self.product_size} {self.product_unit})"

    def price_per_unit(self):
        """Calculate price per unit (g or ml)"""
        return self.price / self.product_size

    class Meta:
        ordering = ['supplier', 'product_name']
        verbose_name = "Foliar Product"
        verbose_name_plural = "Foliar Products"
        unique_together = ['supplier', 'product_name', 'product_size', 'product_unit']
 
class FoliarDrenchCrop(models.Model):
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        help_text='The group this crop belongs to'
    )
    year = models.IntegerField(
        help_text="Year of the crop",
        default=datetime.now().year
    )
    crop_name = models.CharField(
        max_length=100,
        help_text="Name of the crop"
    )
    description = models.TextField(
        null=True,
        blank=True,
        help_text="Description of the crop"
    )
    row_feet = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Row feet"
    )
    row_width = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=3,
        help_text="Row width (feet)"
    )

    def acreage(self):
        return (self.row_feet * self.row_width) / CONST_SQUARE_FEET_PER_ACRE
    
    def __str__(self):
        return self.crop_name
    
    class Meta:
        ordering = ['crop_name']
        verbose_name = "Foliar Crop"
        verbose_name_plural = "Foliar Crops"
        unique_together = ['group', 'crop_name']

class FoliarDrenchRecipe(models.Model):
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        help_text='The group this foliar recipe belongs to'
    )
    year = models.IntegerField(
        help_text="Year of the crop",
        default=datetime.now().year
    )
    name = models.CharField(
        max_length=100,
        help_text="Name of the foliar recipe"
    )
    description = models.TextField(
        null=True,
        blank=True,
        help_text="Purpose and benefits of this foliar recipe"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['name']
        verbose_name = "Foliar Recipe (Crop)"
        verbose_name_plural = "Foliar Recipes (Crops)"

class FoliarDrenchRecipeItem(models.Model):
    foliar_drench_recipe = models.ForeignKey(
        FoliarDrenchRecipe, 
        on_delete=models.CASCADE, 
        related_name='items'
    )
    foliar_drench_product = models.ForeignKey(
        FoliarDrenchProduct, 
        on_delete=models.CASCADE, 
        related_name='recipe_items'
    )
    rate_per_acre = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Rate per acre"
    )
    rate_unit = models.CharField(
        choices=ProductUnits.choices,
        default=ProductUnits.GRAM,
        max_length=20,
        help_text="Unit of measurement (e.g., kg, L)"
    )
    ml_per_gallon = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="ml of product per gallon of water (alternative to rate per acre)"
    )
    
    def __str__(self):
        if self.ml_per_gallon:
            return f"{self.foliar_drench_product.product_name} - {self.ml_per_gallon} ml/gallon"
        return f"{self.foliar_drench_product.product_name} - {self.rate_per_acre} {self.rate_unit} per acre"
    
    class Meta:
        ordering = ['foliar_drench_recipe', 'foliar_drench_product']
        verbose_name = "Foliar Recipe Item"
        verbose_name_plural = "Foliar Recipe Items"
        unique_together = ['foliar_drench_recipe', 'foliar_drench_product']

class FoliarDrenchInventory(models.Model):
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        help_text='The group this foliar drench inventory belongs to'
    )
    foliar_drench_product = models.ForeignKey(
        FoliarDrenchProduct,
        on_delete=models.CASCADE,
        related_name='inventory'
    )
    quantity_on_hand = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Quantity of the foliar drench product on hand"
    )
    
    def __str__(self):
        return f"{self.foliar_drench_product.product_name} - {self.quantity_on_hand} {self.foliar_drench_product.product_unit}"
    
    class Meta:
        ordering = ['foliar_drench_product']
        verbose_name = "Foliar Inventory"
        verbose_name_plural = "Foliar Inventories"
        unique_together = ['group', 'foliar_drench_product']

# Applicator describes the equipment used to apply the foliar drench
class FoliarDrenchApplicator(models.Model):
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        help_text='The group this foliar drench applicator belongs to'
    )
    name = models.CharField(
        max_length=100,
        help_text="Name of the applicator"
    )
    description = models.TextField(
        null=True,
        blank=True,
        help_text="Description of the applicator"
    )
    tank_size = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=1,
        help_text="Tank size in gallons"
    )
    backpack = models.BooleanField(
        default=False,
        help_text="Is this an backpack applicator?"
    )
    agitation = models.BooleanField(
        default=False,
        help_text="Is this an agitation applicator?"
    )
    
    def __str__(self):
        return f"{self.name}" + " - " + str(self.tank_size) + " gallon capacity"
    
    class Meta:
        ordering = ['name']
        verbose_name = "Foliar Applicator"
        verbose_name_plural = "Foliar Applicators"
        unique_together = ['group', 'name']

class FoliarDrenchSchedule(models.Model):
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        help_text='The group this foliar drench schedule belongs to'
    )
    year = models.IntegerField(
        default=datetime.now().year,
        help_text="Year of the crop"
    )
    foliar_drench_crop = models.ForeignKey(
        FoliarDrenchCrop,
        on_delete=models.CASCADE,
        related_name='schedule'
    )
    foliar_drench_recipe = models.ForeignKey(
        FoliarDrenchRecipe,
        on_delete=models.CASCADE,
        related_name='schedule'
    )
    foliar_drench_applicator = models.ForeignKey(
        FoliarDrenchApplicator,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name='schedule'
    )
    water_mode = models.CharField(
        max_length=20,
        choices=WaterMode.choices,
        default=WaterMode.PER_ACRE,
        help_text="Water calculation mode for this schedule"
    )
    # water needed per acre (used when water_mode is PER_ACRE)
    water_required_for_application = models.IntegerField(
        default=20,
        help_text="Number of gallons of water needed for application per acre"
    )
    scheduled_date = models.DateField(
        help_text="Start date of the foliar drench schedule"
    )
    actual_date = models.DateField(
        null=True,
        blank=True,
        help_text="End date of the foliar drench schedule"
    )

    repeat = models.CharField(
        max_length=30,
        choices=RepeatOptions.choices,
        default=RepeatOptions.NONE
    )

    def due_date(self):
        return self.scheduled_date
    
    def get_repeat_display(self):
        repeat_label = dict(RepeatOptions.choices).get(self.repeat, 'None')
        return repeat_label

    def number_of_tanks(self):
        if not self.foliar_drench_applicator:
            return 0
        if self.water_mode == WaterMode.USE_APPLICATOR:
            return 1
        return (self.water_required_for_application * self.foliar_drench_crop.acreage()) / self.foliar_drench_applicator.tank_size
    
    def acre_coverage(self):
        return self.foliar_drench_crop.acreage()
    
    def __str__(self):
        formatted_date = self.scheduled_date.strftime("%m/%d/%Y") if self.scheduled_date else ""
        return f"{self.foliar_drench_crop.crop_name} - {formatted_date}"
    
    # functions needed to show on reminders page
    def class_type(self):
        return "foliar1"
    
    def title_reminder(self):
        return f"Foliar Crop :: {self.foliar_drench_crop.crop_name}"
    
    def notes(self):
        return self.foliar_drench_crop.description

    def completed(self):
        return self.actual_date is not None

    class Meta:
        ordering = ['scheduled_date']
        verbose_name = "Foliar Schedule (Crop)"
        verbose_name_plural = "Foliar Schedules (Crop)"
