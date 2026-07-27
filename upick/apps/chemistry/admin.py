from django.contrib import admin
from .models import Material, ChelationRatio, ChelationCalculation, ChelationCalculationLigand, MaterialPurchase


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ['name', 'material_type', 'molecular_weight', 'element_symbol', 'current_cost_per_gram', 'last_purchase_date', 'is_active', 'group']
    list_filter = ['material_type', 'is_active', 'group']
    search_fields = ['name', 'element_symbol']
    readonly_fields = ['current_cost_per_gram', 'last_purchase_date']
    fieldsets = (
        ('Basic Information', {
            'fields': ('group', 'name', 'material_type', 'molecular_weight')
        }),
        ('Mineral Details', {
            'fields': ('element_symbol', 'element_percentage', 'elemental_atomic_weight'),
            'classes': ('collapse',)
        }),
        ('Cost Information', {
            'fields': ('current_cost_per_gram', 'last_purchase_date'),
        }),
        ('Additional Information', {
            'fields': ('description', 'is_active')
        }),
    )


@admin.register(ChelationRatio)
class ChelationRatioAdmin(admin.ModelAdmin):
    list_display = ['mineral', 'chelator', 'molar_ratio', 'is_recommended', 'group']
    list_filter = ['is_recommended', 'group']
    search_fields = ['mineral__name', 'chelator__name']


class ChelationCalculationLigandInline(admin.TabularInline):
    model = ChelationCalculationLigand
    extra = 0
    readonly_fields = ['chelator_moles', 'chelator_grams']


@admin.register(MaterialPurchase)
class MaterialPurchaseAdmin(admin.ModelAdmin):
    list_display = ['material', 'purchase_date', 'quantity_grams', 'total_cost', 'get_cost_per_gram', 'supplier', 'group']
    list_filter = ['purchase_date', 'material__material_type', 'group']
    search_fields = ['material__name', 'supplier']
    readonly_fields = ['get_cost_per_gram', 'get_quantity_kg', 'get_quantity_lbs']
    fieldsets = (
        ('Purchase Information', {
            'fields': ('material', 'group', 'purchase_date', 'supplier')
        }),
        ('Quantity', {
            'fields': ('quantity_grams', 'get_quantity_kg', 'get_quantity_lbs')
        }),
        ('Cost', {
            'fields': ('total_cost', 'get_cost_per_gram')
        }),
        ('Notes', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
    )
    
    def get_cost_per_gram(self, obj):
        if obj.cost_per_gram:
            return f"${obj.cost_per_gram:.4f}"
        return "-"
    get_cost_per_gram.short_description = 'Cost per Gram'
    
    def get_quantity_kg(self, obj):
        if obj.quantity_kg:
            return f"{obj.quantity_kg:.3f} kg"
        return "-"
    get_quantity_kg.short_description = 'Kilograms'
    
    def get_quantity_lbs(self, obj):
        if obj.quantity_lbs:
            return f"{obj.quantity_lbs:.3f} lbs"
        return "-"
    get_quantity_lbs.short_description = 'Pounds'


@admin.register(ChelationCalculation)
class ChelationCalculationAdmin(admin.ModelAdmin):
    list_display = ['name', 'mineral', 'batch_size_gallons', 'total_batch_cost', 'created_at', 'user', 'group']
    list_filter = ['created_at', 'mineral', 'group']
    search_fields = ['name', 'mineral__name']
    inlines = [ChelationCalculationLigandInline]
    readonly_fields = ['created_at', 'updated_at', 'batch_size_liters', 'elemental_mineral_grams', 
                       'mineral_moles', 'total_chelator_moles_needed', 'concentration_ppm', 'concentration_mg_per_ml',
                       'mineral_cost_per_gram', 'total_mineral_cost', 'total_chelator_cost', 'total_batch_cost', 'cost_per_gallon']
