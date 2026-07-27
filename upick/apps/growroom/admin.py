from django.contrib import admin
from .models import (
    SoilMixIngredient, SoilMixRecipe, SoilMixRecipeItem, SoilMixBatch,
    TrayType, TrayInventory, GrowRoomZone, GrowRoomEquipment,
    SeedingPlan, SeedingBatch, IngredientInventory, WateringSchedule
)


@admin.register(SoilMixIngredient)
class SoilMixIngredientAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'group', 'package_size', 'package_unit', 'price_per_package', 'retired']
    list_filter = ['group', 'category', 'retired']
    search_fields = ['name', 'description']
    ordering = ['category', 'name']


class SoilMixRecipeItemInline(admin.TabularInline):
    model = SoilMixRecipeItem
    extra = 1


@admin.register(SoilMixRecipe)
class SoilMixRecipeAdmin(admin.ModelAdmin):
    list_display = ['name', 'group', 'batch_volume', 'batch_unit', 'is_active']
    list_filter = ['group', 'is_active']
    search_fields = ['name', 'description']
    inlines = [SoilMixRecipeItemInline]


@admin.register(SoilMixBatch)
class SoilMixBatchAdmin(admin.ModelAdmin):
    list_display = ['recipe', 'batch_date', 'batches_made', 'group']
    list_filter = ['group', 'recipe']
    date_hierarchy = 'batch_date'


@admin.register(TrayType)
class TrayTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'cell_count', 'group', 'price_per_tray', 'reusable', 'is_active']
    list_filter = ['group', 'reusable', 'is_active']
    search_fields = ['name', 'description']


@admin.register(TrayInventory)
class TrayInventoryAdmin(admin.ModelAdmin):
    list_display = ['tray_type', 'group', 'quantity_on_hand', 'quantity_in_use']
    list_filter = ['group']


@admin.register(GrowRoomZone)
class GrowRoomZoneAdmin(admin.ModelAdmin):
    list_display = ['name', 'zone_type', 'group', 'tray_capacity', 'has_heat_mat', 'has_grow_lights', 'is_active']
    list_filter = ['group', 'zone_type', 'is_active', 'has_heat_mat', 'has_grow_lights']
    search_fields = ['name', 'description']


@admin.register(GrowRoomEquipment)
class GrowRoomEquipmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'equipment_type', 'zone', 'group', 'wattage', 'is_active']
    list_filter = ['group', 'equipment_type', 'is_active']
    search_fields = ['name', 'brand', 'model_number']


@admin.register(SeedingPlan)
class SeedingPlanAdmin(admin.ModelAdmin):
    list_display = ['variety', 'year', 'seeding_date', 'target_transplant_date', 'plants_needed', 'status', 'group']
    list_filter = ['group', 'year', 'status']
    search_fields = ['variety__variety_name']
    date_hierarchy = 'seeding_date'


@admin.register(SeedingBatch)
class SeedingBatchAdmin(admin.ModelAdmin):
    list_display = ['batch_code', 'variety', 'seeding_date', 'trays_used', 'cells_seeded', 'status', 'group']
    list_filter = ['group', 'status']
    search_fields = ['batch_code', 'variety__variety_name']
    date_hierarchy = 'seeding_date'


@admin.register(IngredientInventory)
class IngredientInventoryAdmin(admin.ModelAdmin):
    list_display = ['ingredient', 'group', 'quantity_on_hand', 'reorder_level']
    list_filter = ['group']


@admin.register(WateringSchedule)
class WateringScheduleAdmin(admin.ModelAdmin):
    list_display = ['zone', 'batch', 'frequency', 'group', 'is_active']
    list_filter = ['group', 'frequency', 'is_active']
