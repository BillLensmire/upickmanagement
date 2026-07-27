from django.db import models
from django.contrib.auth.models import Group
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.planning.models import Supplier
from apps.common.utils import get_photo_user_dir, get_file_user_dir
from decimal import Decimal
from django.db.models import Sum
from django.utils import timezone

def get_photo_upload_path(instance, filename):
    return get_photo_user_dir('perennial_plant_purchase_photos',filename)

def get_file_upload_path(instance, filename):
    return get_file_user_dir('perennial_plant_purchase_files',filename)

class PerennialPlantYearlyApplicationList(models.Model):
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this list belongs to'
    )
    # boolean flag to indicate this record is to be used as a template for future years
    #  this means that this item and all associated task can be used as a template for future years
    is_template = models.BooleanField(default=False)
    plant_class = models.CharField(
        max_length=30,
        choices=[
            ('APPLE_TREE', 'Apple Tree'),
            ('ORANGE_TREE', 'Orange Tree'),
            ('PEACH_TREE', 'Peach Tree'),
            ('PEAR_TREE', 'Pear Tree'),
            ('PLUM_TREE', 'Plum Tree'),
            ('CHERRY_TREE', 'Cherry Tree'),
            ('RASPBERRY_PRIMOCANE', 'Raspberry - Primocane'),
            ('RASPBERRY_FLORICANE', 'Raspberry - Floricane'),
            ('HASKAP', 'Haskap'),
            ('BLUEBERRY', 'Blueberry'),
            ('STRAWBERRY', 'Strawberry'),
            ('VINE', 'Vine'),
            ('BUSH', 'Bush'),
            ('OTHER', 'Other')
        ],
        default='APPLE_TREE'
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.title
    
    class Meta:
        verbose_name = "Perennial Plant Year List"
        verbose_name_plural = "Perennial Plant Year Lists"
        ordering = ['title']

class PerennialPlantYearTask(models.Model):
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this task belongs to'
    )
    perennialplantyearlyapplicationlist = models.ForeignKey(PerennialPlantYearlyApplicationList, on_delete=models.SET_NULL, null=True, blank=True)
    
    STATUS_CHOICES = [
        ('TODO', 'To Do'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    due_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='TODO')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.title
    
    class Meta:
        verbose_name = "Perennial Plant Year Task"
        verbose_name_plural = "Perennial Plant Year Tasks"
        ordering = ['due_date', 'status']

# model for purchase record of perennial plants
class PerennialPlantPurchaseRecord(models.Model):
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this perennial plant belongs to'
    )
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The supplier this perennial plant is from'
    )
    purchase_date = models.DateField(
        help_text="Date of purchase"
    )
    expected_delivery_date = models.DateField(
        help_text="Expected delivery date",
        null=True,
        blank=True
    )
    deposit_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        help_text="Deposit amount for the purchase"
    )
    shipping_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        help_text="Shipping cost for the purchase"
    )
    tax_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        help_text="Tax amount for the purchase"
    )
    other_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        help_text="Other cost for the purchase (add note in notes field if needed)"
    )
    # this field is always calculated and stored
    total_purchase_calculated_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Total calculated cost of the purchase"
    )
    notes = models.TextField(
        blank=True,
        help_text="Additional notes about the purchase"
    )
    
    def __str__(self):
        return f"{self.purchase_date} - {self.supplier.name}"
    
    class Meta:
        ordering = ['purchase_date']
        verbose_name = "Perennial Plant Purchase"
        verbose_name_plural = "Perennial Plant Purchases"

class PerennialPlant(models.Model):
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this perennial plant belongs to'
    )
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The supplier this perennial plant is from'
    )
    perennialplantyearlyapplicationlist = models.ForeignKey(
        PerennialPlantYearlyApplicationList,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text='The list this perennial plant belongs to'
    )
    name = models.CharField(max_length=100)
    plant_type = models.CharField(
        max_length=30,
        choices=[
            ('APPLE_TREE', 'Apple Tree'),
            ('ORANGE_TREE', 'Orange Tree'),
            ('PEACH_TREE', 'Peach Tree'),
            ('PEAR_TREE', 'Pear Tree'),
            ('PLUM_TREE', 'Plum Tree'),
            ('CHERRY_TREE', 'Cherry Tree'),
            ('RASPBERRY_PRIMOCANE', 'Raspberry - Primocane'),
            ('RASPBERRY_FLORICANE', 'Raspberry - Floricane'),
            ('HASKAP', 'Haskap'),
            ('BLUEBERRY', 'Blueberry'),
            ('STRAWBERRY', 'Strawberry'),
            ('GRAPE', 'Grape'),
            ('BUSH', 'Bush'),
            ('OTHER', 'Other')
        ],
        default='OTHER'
    )
    description = models.TextField(blank=True)
    root_stock = models.CharField(max_length=100, blank=True,help_text="Root stock or grafting information")
    # Planting specifications
    spacing_between_plants = models.IntegerField(
        validators=[MinValueValidator(0)],
        help_text="Recommended spacing between plants in feet"
    )
    spacing_between_rows = models.IntegerField(
        validators=[MinValueValidator(0)],
        help_text="Recommended spacing between rows in feet"
    )
    
    # Growth and harvest information
    years_to_maturity = models.IntegerField(
        help_text="Years from planting to first significant harvest",
        validators=[MinValueValidator(0)]
    )
    
    # Maintenance information
    pruning_season = models.CharField(
        max_length=20,
        choices=[
            ('WINTER', 'Winter'),
            ('SPRING', 'Spring'),
            ('SUMMER', 'Summer'),
            ('FALL', 'Fall'),
            ('MULTIPLE', 'Multiple Seasons')
        ],
        default='WINTER',
        blank=True
    )
    pruning_notes = models.TextField(blank=True)
    
    # month/day of harvest start and end
    harvest_start_date = models.DateField(
        help_text="Approximate date when harvest typically begins",
        null=True,
        blank=True
    )
    # month/day of harvest start and end
    harvest_end_date = models.DateField(
        help_text="Approximate date when harvest typically ends",
        null=True,
        blank=True
    )
    
    # Plant characteristics
    height_at_maturity = models.IntegerField(
        help_text="Average height at maturity in feet",
        validators=[MinValueValidator(0)]
    )
    width_at_maturity = models.IntegerField(
        help_text="Average width/spread at maturity in feet",
        validators=[MinValueValidator(0)]
    )
    
    # Additional information
    pollination_requirements = models.TextField(
        help_text="Pollination requirements (self-fertile, needs pollinator, etc.)",
        blank=True
    )
    disease_resistance = models.TextField(
        help_text="Notes on disease resistance",
        blank=True
    )
    pest_susceptibility = models.TextField(
        help_text="Notes on pest susceptibility",
        blank=True
    )
    research_notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name
            
    class Meta:
        ordering = ['name']
        verbose_name = "Perennial Plant"
        verbose_name_plural = "Perennial Plants"

# model for collection of purchased perennial plants
class PerennialPlantPurchaseItem(models.Model):
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this perennial plant belongs to'
    )
    purchase_record = models.ForeignKey(
        PerennialPlantPurchaseRecord,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The purchase record this inventory is for'
    )
    perennialplant = models.ForeignKey(
        PerennialPlant,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The perennial plant this purchase set is for'
    )
    quantity = models.IntegerField(
        validators=[MinValueValidator(1)],
        help_text="Quantity of plants in inventory"
    )
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Unit price of the plants"
    )
    # this field is always calculated and stored
    total_calculated_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Total calculated cost of the plants"
    )
    royalty_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Royalty fee for the plants"
    )
    plant_size = models.CharField(
        max_length=20,
        help_text="Size of the plants"
    )
    notes = models.TextField(
        blank=True,
        help_text="Additional notes about the plants"
    )
    
    def __str__(self):
        return f"{self.perennialplant.name} - {self.quantity} plants"
    
    class Meta:
        ordering = ['perennialplant']
        verbose_name = "Perennial Plant Inventory"
        verbose_name_plural = "Perennial Plant Inventories"

class PerennialPlantPurchaseDocument(models.Model): 
    """
    Model to store documents related to perennial plant purchase records.
    """
    file = models.FileField(
        upload_to=get_file_upload_path,
        help_text='File attachment'
    )
    short_description = models.CharField(
        max_length=100,
        blank=True
    )
    perennial_plant_purchase_record = models.ForeignKey(
        PerennialPlantPurchaseRecord,
        on_delete=models.CASCADE,
        related_name='documents'
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.file.name} - {self.pk}'
