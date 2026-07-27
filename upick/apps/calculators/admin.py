from django.contrib import admin
from .models import (BoronSource, BoronCalculation, SoilBoronCalculation,
                     CoverCropSeed, CoverCropSeedPurchase, CoverCropRecipe, CoverCropRecipeItem,
                     PlantFamily)


@admin.register(BoronSource)
class BoronSourceAdmin(admin.ModelAdmin):
    list_display = ['name', 'group', 'boron_percentage', 'is_active', 'created_at']
    list_filter = ['group', 'is_active']
    search_fields = ['name', 'group__name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(BoronCalculation)
class BoronCalculationAdmin(admin.ModelAdmin):
    list_display = ['name', 'group', 'user', 'bed_width', 'bed_length', 'boron_source_name', 'target_boron_rate', 'created_at']
    list_filter = ['group', 'created_at']
    search_fields = ['name', 'user__username', 'group__name']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'


@admin.register(SoilBoronCalculation)
class SoilBoronCalculationAdmin(admin.ModelAdmin):
    list_display = ['name', 'group', 'user', 'bed_width', 'bed_length', 'boron_source_name', 'calcium_lbs_acre', 'current_boron_ppm', 'target_boron_ppm', 'created_at']
    list_filter = ['group', 'created_at']
    search_fields = ['name', 'user__username', 'group__name']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'


@admin.register(PlantFamily)
class PlantFamilyAdmin(admin.ModelAdmin):
    list_display = ['name', 'common_name', 'group', 'is_active', 'created_at']
    list_filter = ['group', 'is_active']
    search_fields = ['name', 'common_name', 'group__name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(CoverCropSeed)
class CoverCropSeedAdmin(admin.ModelAdmin):
    list_display = ['name', 'group', 'plant_family', 'plant_species', 'is_active', 'created_at']
    list_filter = ['group', 'is_active', 'plant_family']
    search_fields = ['name', 'plant_family__name', 'plant_species', 'group__name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(CoverCropSeedPurchase)
class CoverCropSeedPurchaseAdmin(admin.ModelAdmin):
    list_display = ['seed', 'group', 'supplier', 'purchase_date', 'bag_size_lbs', 'price_per_bag', 'quantity', 'created_at']
    list_filter = ['group', 'purchase_date', 'supplier']
    search_fields = ['seed__name', 'supplier__name', 'group__name', 'lot_number']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'purchase_date'


@admin.register(CoverCropRecipe)
class CoverCropRecipeAdmin(admin.ModelAdmin):
    list_display = ['name', 'group', 'user', 'created_at']
    list_filter = ['group', 'created_at']
    search_fields = ['name', 'user__username', 'group__name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(CoverCropRecipeItem)
class CoverCropRecipeItemAdmin(admin.ModelAdmin):
    list_display = ['recipe', 'seed', 'rate_oz_per_acre']
    list_filter = ['recipe__group', 'seed__plant_family']
    search_fields = ['recipe__name', 'seed__name']
