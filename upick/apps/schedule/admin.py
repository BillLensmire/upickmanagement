
from django.contrib import admin

from .models import SoilAmendmentType, SoilAmendmentSchedule


@admin.register(SoilAmendmentType)
class SoilAmendmentTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'group', 'created_at', 'updated_at')
    search_fields = ('name',)
    list_filter = ('group',)


@admin.register(SoilAmendmentSchedule)
class SoilAmendmentScheduleAdmin(admin.ModelAdmin):
    list_display = ('group', 'produce_plan', 'plant_schedule', 'amendment_type', 'schedule_type')
    search_fields = ('plant__name', 'amendment_type__name', 'produce_plan__name', 'plant_schedule__variety__variety_name')
    list_filter = ('group', 'amendment_type', 'schedule_type', 'applied')

