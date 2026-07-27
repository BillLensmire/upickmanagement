from django.contrib import admin
from .models import (
    StandardOperationProcedure, SopMaterials, SopEquipment, SopSteps,
    SopStepPhoto, SopStepFile, SopStepVideo, SopTasks, SopIrrigation,
    StandardGrowingProcedure, SGOPPhase, SGOPStep, SGOPMineralApplication, SGOPResearchLink
)


@admin.register(StandardOperationProcedure)
class StandardOperationProcedureAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'created_by', 'created_at']
    list_filter = ['category', 'group']
    search_fields = ['title', 'description']


@admin.register(SopMaterials)
class SopMaterialsAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'quantity', 'unit']
    list_filter = ['category']
    search_fields = ['name']


@admin.register(SopEquipment)
class SopEquipmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'quantity']
    search_fields = ['name']


@admin.register(SopSteps)
class SopStepsAdmin(admin.ModelAdmin):
    list_display = ['standard_operation_procedure', 'step_number']
    list_filter = ['standard_operation_procedure']


@admin.register(SopTasks)
class SopTasksAdmin(admin.ModelAdmin):
    list_display = ['task_name', 'sop_step', 'assign_to', 'due_date', 'status']
    list_filter = ['status', 'assign_to']
    search_fields = ['task_name']


# SGOP Admin Classes
@admin.register(StandardGrowingProcedure)
class StandardGrowingProcedureAdmin(admin.ModelAdmin):
    list_display = ['title', 'plant_type', 'plant', 'perennial_plant', 'status', 'version', 'created_by']
    list_filter = ['plant_type', 'status', 'group']
    search_fields = ['title', 'description', 'key_success_factors']
    date_hierarchy = 'created_at'


class SGOPStepInline(admin.TabularInline):
    model = SGOPStep
    extra = 1


class SGOPMineralApplicationInline(admin.TabularInline):
    model = SGOPMineralApplication
    extra = 1


@admin.register(SGOPPhase)
class SGOPPhaseAdmin(admin.ModelAdmin):
    list_display = ['name', 'sgop', 'phase_type', 'order', 'timing_display']
    list_filter = ['phase_type', 'sgop']
    search_fields = ['name', 'description', 'key_actions']
    inlines = [SGOPStepInline, SGOPMineralApplicationInline]


@admin.register(SGOPStep)
class SGOPStepAdmin(admin.ModelAdmin):
    list_display = ['title', 'phase', 'step_number', 'step_type', 'is_critical']
    list_filter = ['step_type', 'is_critical']
    search_fields = ['title', 'instruction']


@admin.register(SGOPMineralApplication)
class SGOPMineralApplicationAdmin(admin.ModelAdmin):
    list_display = ['mineral_name', 'phase', 'application_method', 'rate', 'frequency']
    list_filter = ['application_method']
    search_fields = ['mineral_name', 'purpose']


@admin.register(SGOPResearchLink)
class SGOPResearchLinkAdmin(admin.ModelAdmin):
    list_display = ['sgop', 'phase', 'step', 'research_entry_id']
    list_filter = ['sgop']
