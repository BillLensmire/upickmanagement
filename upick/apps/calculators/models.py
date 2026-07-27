from django.db import models
from django.contrib.auth.models import Group, User
from django.utils.translation import gettext_lazy as _
from decimal import Decimal
from apps.planning.models import Supplier


class BoronSource(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='boron_sources')
    name = models.CharField(max_length=100, help_text=_('Name of the boron source (e.g., Borax, Solubor)'))
    boron_percentage = models.DecimalField(max_digits=5, decimal_places=2, help_text=_('Percentage of elemental boron (e.g., 11.3 for Borax)'))
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        unique_together = ['group', 'name']
        verbose_name = _('Boron Source')
        verbose_name_plural = _('Boron Sources')

    def __str__(self):
        return f"{self.name} ({self.boron_percentage}% B)"

    @property
    def boron_fraction(self):
        return self.boron_percentage / Decimal('100')


class BoronCalculation(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='boron_calculations')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='boron_calculations')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    name = models.CharField(max_length=200, blank=True, help_text=_('Optional name for this calculation'))
    
    bed_width = models.DecimalField(max_digits=10, decimal_places=2, help_text=_('Bed width in feet'))
    bed_length = models.DecimalField(max_digits=10, decimal_places=2, help_text=_('Bed length in feet'))
    boron_source = models.ForeignKey(BoronSource, on_delete=models.SET_NULL, null=True, related_name='boron_calculations', help_text=_('Boron source material'))
    boron_source_name = models.CharField(max_length=100, blank=True, help_text=_('Boron source name at time of calculation'))
    boron_source_percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text=_('Boron percentage at time of calculation'))
    target_boron_rate = models.DecimalField(max_digits=10, decimal_places=2, help_text=_('Target elemental boron in lbs/acre'))
    annual_rainfall = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text=_('Annual rainfall in inches'))
    
    bed_area_sq_ft = models.DecimalField(max_digits=15, decimal_places=2)
    bed_area_acres = models.DecimalField(max_digits=15, decimal_places=6)
    elemental_boron_needed = models.DecimalField(max_digits=15, decimal_places=4)
    source_material_needed = models.DecimalField(max_digits=15, decimal_places=4)
    source_material_grams = models.DecimalField(max_digits=15, decimal_places=2)
    source_material_kg = models.DecimalField(max_digits=15, decimal_places=4)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = _('Boron Calculation')
        verbose_name_plural = _('Boron Calculations')
    
    def __str__(self):
        if self.name:
            return f"{self.name} ({self.created_at.strftime('%Y-%m-%d')})"
        return f"Boron Calc - {self.created_at.strftime('%Y-%m-%d %H:%M')}"


class SoilBoronCalculation(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='soil_boron_calculations')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='soil_boron_calculations')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    name = models.CharField(max_length=200, blank=True, help_text=_('Optional name for this calculation'))
    
    bed_width = models.DecimalField(max_digits=10, decimal_places=2, help_text=_('Bed width in feet'))
    bed_length = models.DecimalField(max_digits=10, decimal_places=2, help_text=_('Bed length in feet'))
    current_boron_ppm = models.DecimalField(max_digits=10, decimal_places=2, help_text=_('Current boron in PPM'))
    calcium_lbs_acre = models.DecimalField(max_digits=10, decimal_places=2, help_text=_('Calcium in lbs/acre'))
    target_boron_ppm = models.DecimalField(max_digits=10, decimal_places=2, default=3.0, help_text=_('Target boron in PPM'))
    boron_source = models.ForeignKey(BoronSource, on_delete=models.SET_NULL, null=True, related_name='soil_boron_calculations', help_text=_('Boron source material'))
    boron_source_name = models.CharField(max_length=100, blank=True, help_text=_('Boron source name at time of calculation'))
    boron_source_percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text=_('Boron percentage at time of calculation'))
    
    calcium_ppm = models.DecimalField(max_digits=15, decimal_places=2)
    recommended_boron_ppm = models.DecimalField(max_digits=10, decimal_places=2)
    boron_deficit_ppm = models.DecimalField(max_digits=10, decimal_places=2)
    bed_area_sq_ft = models.DecimalField(max_digits=15, decimal_places=2)
    bed_area_acres = models.DecimalField(max_digits=15, decimal_places=6)
    elemental_boron_needed_lbs = models.DecimalField(max_digits=15, decimal_places=4)
    elemental_boron_for_bed = models.DecimalField(max_digits=15, decimal_places=4)
    source_material_needed = models.DecimalField(max_digits=15, decimal_places=4)
    source_material_grams = models.DecimalField(max_digits=15, decimal_places=2)
    source_material_kg = models.DecimalField(max_digits=15, decimal_places=4)
    boron_calcium_ratio_current = models.DecimalField(max_digits=10, decimal_places=2)
    boron_calcium_ratio_target = models.DecimalField(max_digits=10, decimal_places=2)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = _('Soil Boron Calculation')
        verbose_name_plural = _('Soil Boron Calculations')
    
    def __str__(self):
        if self.name:
            return f"{self.name} ({self.created_at.strftime('%Y-%m-%d')})"
        return f"Soil Boron Calc - {self.created_at.strftime('%Y-%m-%d %H:%M')}"


class PlantFamily(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='plant_families')
    name = models.CharField(max_length=100, help_text=_('Botanical family name (e.g., Brassicaceae, Fabaceae)'))
    common_name = models.CharField(max_length=100, blank=True, help_text=_('Common name (e.g., Mustard family, Pea family)'))
    description = models.TextField(blank=True, null=True, help_text=_('Description of this plant family'))
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        unique_together = ['group', 'name']
        verbose_name = _('Plant Family')
        verbose_name_plural = _('Plant Families')

    def __str__(self):
        if self.common_name:
            return f"{self.name} ({self.common_name})"
        return self.name


class CoverCropSeed(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='covercrop_seeds')
    name = models.CharField(max_length=100, help_text=_('Name of the cover crop seed'))
    plant_family = models.ForeignKey(PlantFamily, on_delete=models.SET_NULL, null=True, blank=True, related_name='seeds', help_text=_('Botanical family'))
    plant_species = models.CharField(max_length=100, blank=True, help_text=_('Species name'))
    description = models.TextField(blank=True, null=True, help_text=_('Additional notes about this seed'))
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        unique_together = ['group', 'name']
        verbose_name = _('Cover Crop Seed')
        verbose_name_plural = _('Cover Crop Seeds')

    def __str__(self):
        return self.name

    def latest_purchase(self):
        return self.purchases.order_by('-purchase_date').first()

    def price_per_oz(self):
        purchase = self.latest_purchase()
        if purchase and purchase.bag_size_lbs > 0:
            price_per_lb = purchase.price_per_bag / purchase.bag_size_lbs
            return price_per_lb / Decimal('16')
        return None


class CoverCropSeedPurchase(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='covercrop_seed_purchases')
    seed = models.ForeignKey(CoverCropSeed, on_delete=models.CASCADE, related_name='purchases')
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True, related_name='covercrop_seed_purchases')
    purchase_date = models.DateField(help_text=_('Date of purchase'))
    bag_size_lbs = models.DecimalField(max_digits=10, decimal_places=2, help_text=_('Bag size in pounds'))
    price_per_bag = models.DecimalField(max_digits=10, decimal_places=2, help_text=_('Price per bag'))
    quantity = models.IntegerField(default=1, help_text=_('Number of bags purchased'))
    lot_number = models.CharField(max_length=100, blank=True, help_text=_('Lot number for tracking'))
    notes = models.TextField(blank=True, null=True, help_text=_('Additional notes'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-purchase_date']
        verbose_name = _('Cover Crop Seed Purchase')
        verbose_name_plural = _('Cover Crop Seed Purchases')

    def __str__(self):
        return f"{self.seed.name} - {self.purchase_date} ({self.quantity} x {self.bag_size_lbs} lbs)"

    def total_cost(self):
        return self.price_per_bag * self.quantity

    def price_per_lb(self):
        if self.bag_size_lbs > 0:
            return self.price_per_bag / self.bag_size_lbs
        return Decimal('0')

    def price_per_oz(self):
        return self.price_per_lb() / Decimal('16')


class CoverCropRecipe(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='covercrop_recipes')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='covercrop_recipes')
    name = models.CharField(max_length=200, help_text=_('Name of the cover crop recipe'))
    description = models.TextField(blank=True, null=True, help_text=_('Purpose and benefits of this cover crop mix'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        unique_together = ['group', 'name']
        verbose_name = _('Cover Crop Recipe')
        verbose_name_plural = _('Cover Crop Recipes')

    def __str__(self):
        return self.name

    def total_rate_oz_per_acre(self):
        return sum(item.rate_oz_per_acre for item in self.items.all())


class CoverCropRecipeItem(models.Model):
    recipe = models.ForeignKey(CoverCropRecipe, on_delete=models.CASCADE, related_name='items')
    seed = models.ForeignKey(CoverCropSeed, on_delete=models.CASCADE, related_name='recipe_items')
    rate_oz_per_acre = models.DecimalField(max_digits=10, decimal_places=2, help_text=_('Seeding rate in oz/acre'))

    class Meta:
        ordering = ['seed__name']
        unique_together = ['recipe', 'seed']
        verbose_name = _('Cover Crop Recipe Item')
        verbose_name_plural = _('Cover Crop Recipe Items')

    def __str__(self):
        return f"{self.seed.name} - {self.rate_oz_per_acre} oz/acre"

    def rate_lbs_per_acre(self):
        return self.rate_oz_per_acre / Decimal('16')

