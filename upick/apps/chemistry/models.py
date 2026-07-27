from django.db import models
from django.contrib.auth.models import Group, User
from django.utils.translation import gettext_lazy as _
from decimal import Decimal


MATERIAL_TYPE_CHOICES = [
    ('mineral', 'Mineral'),
    ('chelator', 'Chelator'),
]


class Material(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='chemistry_materials')
    name = models.CharField(max_length=100)
    material_type = models.CharField(max_length=20, choices=MATERIAL_TYPE_CHOICES)
    molecular_weight = models.DecimalField(max_digits=10, decimal_places=4, help_text=_('Molecular weight in g/mol'))
    element_symbol = models.CharField(max_length=10, blank=True, null=True, help_text=_('Chemical symbol (e.g., Fe, Mn)'))
    element_percentage = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True, help_text=_('Elemental percentage for mineral salts'))
    elemental_atomic_weight = models.DecimalField(max_digits=10, decimal_places=4, blank=True, null=True, help_text=_('Atomic weight of the element (g/mol) - used for mole calculations'))
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    current_cost_per_gram = models.DecimalField(max_digits=10, decimal_places=4, blank=True, null=True, help_text=_('Current cost per gram (auto-updated from latest purchase)'))
    last_purchase_date = models.DateField(blank=True, null=True, help_text=_('Date of most recent purchase'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['material_type', 'name']
        unique_together = ['group', 'name', 'material_type']
        verbose_name = _('Material')
        verbose_name_plural = _('Materials')
    
    def __str__(self):
        return f"{self.name} ({self.get_material_type_display()})"


class MaterialPurchase(models.Model):
    material = models.ForeignKey(Material, on_delete=models.CASCADE, related_name='purchases')
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='material_purchases')
    purchase_date = models.DateField(help_text=_('Date of purchase'))
    quantity_grams = models.DecimalField(max_digits=10, decimal_places=2, help_text=_('Quantity purchased in grams'))
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, help_text=_('Total cost of purchase'))
    supplier = models.CharField(max_length=200, blank=True, help_text=_('Where purchased from'))
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-purchase_date', '-created_at']
        verbose_name = _('Material Purchase')
        verbose_name_plural = _('Material Purchases')
    
    def __str__(self):
        return f"{self.material.name} - {self.purchase_date.strftime('%Y-%m-%d')} ({self.quantity_grams}g)"
    
    @property
    def cost_per_gram(self):
        if self.quantity_grams and self.total_cost:
            return self.total_cost / self.quantity_grams
        return None
    
    @property
    def quantity_kg(self):
        if self.quantity_grams:
            return self.quantity_grams / 1000
        return None
    
    @property
    def quantity_lbs(self):
        if self.quantity_grams:
            return self.quantity_grams / Decimal('453.592')
        return None
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.update_material_cost()
    
    def delete(self, *args, **kwargs):
        material = self.material
        super().delete(*args, **kwargs)
        self.update_material_cost_for_material(material)
    
    def update_material_cost(self):
        self.update_material_cost_for_material(self.material)
    
    @staticmethod
    def update_material_cost_for_material(material):
        latest_purchase = MaterialPurchase.objects.filter(material=material).order_by('-purchase_date', '-created_at').first()
        if latest_purchase:
            material.current_cost_per_gram = latest_purchase.cost_per_gram
            material.last_purchase_date = latest_purchase.purchase_date
        else:
            material.current_cost_per_gram = None
            material.last_purchase_date = None
        material.save()


class ChelationRatio(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='chelation_ratios')
    mineral = models.ForeignKey(Material, on_delete=models.CASCADE, related_name='mineral_ratios', limit_choices_to={'material_type': 'mineral'})
    chelator = models.ForeignKey(Material, on_delete=models.CASCADE, related_name='chelator_ratios', limit_choices_to={'material_type': 'chelator'})
    molar_ratio = models.DecimalField(max_digits=5, decimal_places=2, help_text=_('Chelator:Mineral molar ratio'))
    weight_ratio_override = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True, help_text=_('Optional weight ratio for special cases'))
    notes = models.TextField(blank=True, null=True)
    is_recommended = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['mineral__name', 'chelator__name']
        unique_together = ['group', 'mineral', 'chelator']
        verbose_name = _('Chelation Ratio')
        verbose_name_plural = _('Chelation Ratios')
    
    def __str__(self):
        return f"{self.mineral.name} + {self.chelator.name} ({self.molar_ratio}:1)"


class ChelationCalculation(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='chelation_calculations')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='chelation_calculations')
    name = models.CharField(max_length=200, blank=True, help_text=_('Optional name for this calculation'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    batch_size_gallons = models.DecimalField(max_digits=10, decimal_places=2, help_text=_('Batch size in gallons'))
    batch_size_liters = models.DecimalField(max_digits=10, decimal_places=4)
    
    mineral = models.ForeignKey(Material, on_delete=models.CASCADE, related_name='calculations')
    mineral_amount_grams = models.DecimalField(max_digits=10, decimal_places=4)
    mineral_is_salt = models.BooleanField(default=False)
    
    elemental_mineral_grams = models.DecimalField(max_digits=15, decimal_places=4)
    mineral_moles = models.DecimalField(max_digits=15, decimal_places=6)
    total_chelator_moles_needed = models.DecimalField(max_digits=15, decimal_places=6)
    concentration_ppm = models.DecimalField(max_digits=15, decimal_places=2)
    concentration_mg_per_ml = models.DecimalField(max_digits=15, decimal_places=4)
    
    mineral_cost_per_gram = models.DecimalField(max_digits=10, decimal_places=4, blank=True, null=True, help_text=_('Cost per gram at time of calculation'))
    total_mineral_cost = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, help_text=_('Total cost of mineral for this batch'))
    total_chelator_cost = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, help_text=_('Total cost of all chelators for this batch'))
    total_batch_cost = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, help_text=_('Total cost of batch (mineral + chelators)'))
    cost_per_gallon = models.DecimalField(max_digits=10, decimal_places=4, blank=True, null=True, help_text=_('Cost per gallon of solution'))
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = _('Chelation Calculation')
        verbose_name_plural = _('Chelation Calculations')
    
    def __str__(self):
        if self.name:
            return f"{self.name} ({self.created_at.strftime('%Y-%m-%d')})"
        return f"{self.mineral.name} Chelation - {self.created_at.strftime('%Y-%m-%d %H:%M')}"


class ChelationCalculationLigand(models.Model):
    calculation = models.ForeignKey(ChelationCalculation, on_delete=models.CASCADE, related_name='ligands')
    chelator = models.ForeignKey(Material, on_delete=models.CASCADE)
    molar_ratio = models.DecimalField(max_digits=5, decimal_places=2)
    percentage = models.DecimalField(max_digits=5, decimal_places=2, help_text=_('Percentage of total chelation (0-100)'))
    chelator_moles = models.DecimalField(max_digits=15, decimal_places=6)
    chelator_grams = models.DecimalField(max_digits=15, decimal_places=4)
    chelator_cost_per_gram = models.DecimalField(max_digits=10, decimal_places=4, blank=True, null=True, help_text=_('Cost per gram at time of calculation'))
    ligand_cost = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, help_text=_('Total cost of this ligand'))
    order = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['order']
        verbose_name = _('Calculation Ligand')
        verbose_name_plural = _('Calculation Ligands')
    
    def __str__(self):
        return f"{self.chelator.name} - {self.percentage}%"


class FoliarRecommendation(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='foliar_recommendations')
    mineral = models.ForeignKey(Material, on_delete=models.CASCADE, related_name='foliar_recommendations', limit_choices_to={'material_type': 'mineral'})
    element_symbol = models.CharField(max_length=10, help_text=_('Chemical symbol (e.g., Ca, Fe, Mn)'))
    min_ppm = models.DecimalField(max_digits=10, decimal_places=2, help_text=_('Minimum recommended PPM for foliar application'))
    max_ppm = models.DecimalField(max_digits=10, decimal_places=2, help_text=_('Maximum recommended PPM for foliar application'))
    notes = models.TextField(help_text=_('Application notes, warnings, and best practices'))
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['element_symbol']
        unique_together = ['group', 'mineral']
        verbose_name = _('Foliar Recommendation')
        verbose_name_plural = _('Foliar Recommendations')
    
    def __str__(self):
        return f"{self.element_symbol} ({self.min_ppm}-{self.max_ppm} ppm)"


INSTRUCTION_TYPE_CHOICES = [
    ('global', 'Global (appears in all calculations)'),
    ('mineral', 'Mineral-Specific'),
    ('chelator', 'Chelator-Specific'),
]


class CalculationInstruction(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='calculation_instructions')
    instruction_type = models.CharField(max_length=20, choices=INSTRUCTION_TYPE_CHOICES, help_text=_('Type of instruction'))
    material = models.ForeignKey(Material, on_delete=models.CASCADE, related_name='instructions', blank=True, null=True, help_text=_('Leave blank for global instructions'))
    title = models.CharField(max_length=200, help_text=_('Instruction title (e.g., "Mixing Instructions", "Safety Notes")'))
    content = models.TextField(help_text=_('Detailed instruction text'))
    order = models.PositiveIntegerField(default=0, help_text=_('Display order (lower numbers appear first)'))
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['order', 'title']
        verbose_name = _('Calculation Instruction')
        verbose_name_plural = _('Calculation Instructions')
    
    def __str__(self):
        if self.instruction_type == 'global':
            return f"Global: {self.title}"
        elif self.material:
            return f"{self.material.name}: {self.title}"
        return self.title
    
    def clean(self):
        from django.core.exceptions import ValidationError
        if self.instruction_type in ['mineral', 'chelator'] and not self.material:
            raise ValidationError(_('Material is required for mineral and chelator instructions'))
        if self.instruction_type == 'global' and self.material:
            raise ValidationError(_('Material should be blank for global instructions'))
        if self.instruction_type == 'mineral' and self.material and self.material.material_type != 'mineral':
            raise ValidationError(_('Selected material must be a mineral'))
        if self.instruction_type == 'chelator' and self.material and self.material.material_type != 'chelator':
            raise ValidationError(_('Selected material must be a chelator'))
