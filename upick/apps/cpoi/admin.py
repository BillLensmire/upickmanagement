from django.contrib import admin
from .models import (
    PlantCategory, PlantType, CriticalPointInfluence,
    GrowthPhase, PlantHealthLevel, MineralInteraction, ApplicationMethod
)


@admin.register(PlantCategory)
class PlantCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'group', 'created_at']
    list_filter = ['group', 'created_at']
    search_fields = ['name', 'description']


@admin.register(PlantType)
class PlantTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'is_annual', 'group', 'created_at']
    list_filter = ['category', 'is_annual', 'group', 'created_at']
    search_fields = ['name', 'description']


@admin.register(CriticalPointInfluence)
class CriticalPointInfluenceAdmin(admin.ModelAdmin):
    list_display = ['name', 'plant_type', 'timing_days_low', 'timing_days_high', 'order', 'group']
    list_filter = ['plant_type', 'group', 'created_at']
    search_fields = ['name', 'critical_minerals', 'purpose']
    ordering = ['plant_type', 'order', 'timing_days_low']


@admin.register(GrowthPhase)
class GrowthPhaseAdmin(admin.ModelAdmin):
    list_display = ['name', 'phase_type', 'group', 'created_at']
    list_filter = ['phase_type', 'group', 'created_at']
    search_fields = ['name', 'description', 'key_minerals']


@admin.register(PlantHealthLevel)
class PlantHealthLevelAdmin(admin.ModelAdmin):
    list_display = ['level', 'name', 'group', 'created_at']
    list_filter = ['level', 'group', 'created_at']
    search_fields = ['name', 'description', 'mineral_requirements']
    ordering = ['level']


@admin.register(MineralInteraction)
class MineralInteractionAdmin(admin.ModelAdmin):
    list_display = ['name', 'interaction_type', 'minerals_involved', 'group', 'created_at']
    list_filter = ['interaction_type', 'group', 'created_at']
    search_fields = ['name', 'minerals_involved', 'description']


@admin.register(ApplicationMethod)
class ApplicationMethodAdmin(admin.ModelAdmin):
    list_display = ['name', 'method_type', 'priority', 'group', 'created_at']
    list_filter = ['method_type', 'group', 'created_at']
    search_fields = ['name', 'description']
    ordering = ['priority', 'name']
