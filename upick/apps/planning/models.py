from django.db import models
from django.contrib.auth.models import Group
from apps.plants.models import Plant, Variety
from datetime import datetime
from django.core.validators import MinValueValidator
from apps.common.utils import get_photo_user_dir, get_file_user_dir

def get_photo_upload_path(instance, filename):
    return get_photo_user_dir('annual_plant_purchase_photos',filename)

def get_file_upload_path(instance, filename):
    return get_file_user_dir('annual_plant_purchase_files',filename)

class SupplierCategory(models.TextChoices):
    MINERAL = 'MINERAL', 'Mineral'
    FERTILIZER = 'FERTILIZER', 'Fertilizer'
    SEED = 'SEED', 'Seed'
    BENEFICIAL = 'BENEFICIAL', 'Beneficial'
    FOLIAR_DRENCH = 'FOLIAR_DRENCH', 'Foliar or Drench'
    PERENNIAL = 'PERENNIAL', 'Perennial'
    NOT_SPECIFIED = 'NOT_SPECIFIED', 'Not specified'

    def get_value(self, key):
        return getattr(self, key)

class Supplier(models.Model):
    group = models.ForeignKey(
       Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this supplier belongs to'
    )
    
    """
    Model to track suppliers of minerals and other ingredients
    """
    category = models.CharField(
        max_length=20,
        choices=SupplierCategory.choices,
        default=SupplierCategory.NOT_SPECIFIED,
        help_text="Category of the supplier"
    )
    name = models.CharField(max_length=100, help_text="Name of the supplier")
    website = models.URLField(blank=True, help_text="Supplier's website")
    contact_name = models.CharField(max_length=100, blank=True, help_text="Contact person name")
    contact_email = models.EmailField(blank=True, help_text="Contact email address")
    contact_phone = models.CharField(max_length=20, blank=True, help_text="Contact phone number")
    shipping_notes = models.TextField(blank=True, help_text="Notes about shipping options and costs")
    account_number = models.CharField(max_length=50, blank=True, help_text="Your account number with this supplier")
    notes = models.TextField(blank=True, help_text="Additional notes about this supplier")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True) 

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class SeedInventory(models.Model):
    plant = models.ForeignKey(Plant, on_delete=models.CASCADE)
    source = models.ForeignKey(Supplier, on_delete=models.CASCADE)
    group = models.ForeignKey(Group, on_delete=models.CASCADE, null=True, help_text='The group this seed inventory belongs to')
    purchase_date = models.DateField()
    lot_number = models.CharField(max_length=50, blank=True)
    packet_size = models.CharField(max_length=50, help_text="Size or weight of the seed packet")
    seeds_per_packet = models.IntegerField(null=True, blank=True, help_text="Approximate number of seeds")
    cost = models.DecimalField(max_digits=6, decimal_places=2)
    germination_rate = models.IntegerField(null=True, blank=True, help_text="Known germination rate percentage")
    germination_test_date = models.DateField(null=True, blank=True)
    expiration_date = models.DateField(null=True, blank=True)
    seeds_remaining = models.IntegerField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.plant.name} - {self.source.name} ({self.purchase_date})"

    class Meta:
        ordering = ['-purchase_date', 'plant__name']
        verbose_name_plural = "Seed inventories"

class SupplierDocument(models.Model):
    """
    Model to store documents related to suppliers.
    """
    file = models.FileField(upload_to=get_file_upload_path)
    short_description = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    supplier = models.ForeignKey('Supplier', on_delete=models.CASCADE, related_name='documents')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.file.name} - {self.pk}'

class GardenConfiguration(models.Model):
    """
    Model to store garden configuration settings.
    """
    group = models.ForeignKey(
       Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this garden configuration belongs to'
    )
    # Garden Bed Defaults
    default_bed_length = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        help_text="Default length for new garden beds (feet)"
    )
    default_bed_width = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        help_text="Default width for new garden beds (feet)"
    )
    
    # Growing Season
    growing_zone = models.CharField(
        max_length=10,
        help_text="USDA growing zone (e.g., '6b')",
        blank=True
    )
    
    # Location
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        help_text="Garden latitude for sun calculations"
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        help_text="Garden longitude for sun calculations"
    )
    city = models.CharField(
        max_length=100,
        blank=True,
        help_text="City name for weather lookups"
    )
    state = models.CharField(
        max_length=2,
        blank=True,
        help_text="Two-letter state abbreviation"
    )
    zip_code = models.CharField(
        max_length=10,
        blank=True,
        help_text="ZIP code"
    )
    
    # NWS grid data (auto-populated from NWS Points API)
    nws_grid_office = models.CharField(
        max_length=10,
        blank=True,
        help_text="NWS forecast office identifier (e.g., 'TOP')"
    )
    nws_grid_x = models.IntegerField(
        null=True,
        blank=True,
        help_text="NWS grid X coordinate"
    )
    nws_grid_y = models.IntegerField(
        null=True,
        blank=True,
        help_text="NWS grid Y coordinate"
    )
    nws_station_id = models.CharField(
        max_length=20,
        blank=True,
        help_text="Nearest NWS observation station ID"
    )
    nws_radar_station = models.CharField(
        max_length=10,
        blank=True,
        help_text="Nearest NWS radar station"
    )
    nws_county_zone = models.CharField(
        max_length=10,
        blank=True,
        help_text="NWS county/zone for alerts"
    )
    weather_alerts_enabled = models.BooleanField(
        default=True,
        help_text="Enable weather alert monitoring"
    )
    weather_email_enabled = models.BooleanField(
        default=True,
        help_text="Enable weather alert email notifications"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    #def save(self, *args, **kwargs):
    #    if not self.pk and GardenConfiguration.objects.exists():
    #        raise ValidationError('There can be only one GardenConfiguration instance')
    #    return super(GardenConfiguration, self).save(*args, **kwargs)

    #@classmethod
    #def get_settings(cls):
    #    config = cls.objects.first()
    #    if config is None:
    #        config = cls.objects.create(
    #            default_bed_length=100.0,
    #            default_bed_width=3.0,
    #            spring_frost_date=settings.SPRING_FROST_DATE if hasattr(settings, 'SPRING_FROST_DATE') else None,
    #            fall_frost_date=settings.FALL_FROST_DATE if hasattr(settings, 'FALL_FROST_DATE') else None
    #        )
    #    return config
    
    @classmethod
    def get_settings_group(cls, group):
        config = cls.objects.filter(group=group).first()
        if config is None:
            config = cls.objects.create(
                default_bed_length=100.0,
                default_bed_width=3.0,
                group=group
            )
        return config

    class Meta:
        verbose_name = "Garden Configuration"
        verbose_name_plural = "Garden Configuration"

class CropRotationRule(models.Model):
    plant_family = models.CharField(max_length=100)
    years_before_repeat = models.IntegerField(default=3)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    group = models.ForeignKey(
       Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this crop rotation rule belongs to'
    )

    class Meta:
        ordering = ['plant_family']

# model for purchase record of annual plants
# this is a separate model from AnnualPlantPurchaseItem
#   because the purchase record is a separate entity from the inventory
#   and the inventory is a separate entity from the purchase record
class AnnualPlantPurchaseRecord(models.Model):
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this annual plant belongs to'
    )
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The supplier this annual plant is from'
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
        verbose_name = "Annual Plant Purchase"
        verbose_name_plural = "Annual Plant Purchases"

# model for collection of purchased annual plants
class AnnualPlantPurchaseItem(models.Model):
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this annual plant belongs to'
    )
    purchase_record = models.ForeignKey(
        AnnualPlantPurchaseRecord,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The purchase record this inventory is for'
    )
    plant = models.ForeignKey(
        Plant,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The plant this purchase set is for'
    )
    variety = models.ForeignKey(
        Variety,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The variety this purchase set is for'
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
        default='seed',
        help_text="Size of the plants"
    )
    notes = models.TextField(
        blank=True,
        help_text="Additional notes about the plants"
    )
    
    def __str__(self):
        return f"{self.plant.name} - {self.quantity} plants"
    
    class Meta:
        ordering = ['plant']
        verbose_name = "Annual Plant Inventory"
        verbose_name_plural = "Annual Plant Inventories"


class AnnualPlantPurchaseDocument(models.Model): 
    """
    Model to store documents related to annual plant purchase records.
    """
    file = models.FileField(upload_to=get_file_upload_path, help_text='File attachment')
    short_description = models.CharField(max_length=100, blank=True)
    annual_plant_purchase_record = models.ForeignKey('AnnualPlantPurchaseRecord', on_delete=models.CASCADE, related_name='documents')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.file.name} - {self.pk}'

