from django.db import models
from django.contrib.auth.models import Group
from apps.common.utils import get_photo_user_dir, get_file_user_dir
from django.core.validators import MinValueValidator
from apps.common.models import ProductUnits
from apps.foliars.models import FoliarDrenchRecipe

def get_photo_upload_path(instance, filename):
    return get_photo_user_dir('soiltests',filename)

def get_file_upload_path(instance, filename):
    return get_file_user_dir('soiltests',filename)

class SoilTest(models.Model):
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        help_text='The group this soil test belongs to'
    )
    sample_date = models.DateField(
        help_text='The date the soil sample was taken'
    )
    description = models.TextField(
        help_text='A description of the soil test'
    )
    lab_name = models.CharField(
        max_length=100,
        help_text='The name of the lab that performed the soil test'
    )
    lab_url = models.URLField(
        null=True,
        blank=True,
        help_text='The URL of the lab that performed the soil test'
    )
    sample_location = models.CharField(
        max_length=100,
        help_text='The location of the soil sample'
    )
    report_from_lab = models.FileField(
        upload_to=get_file_upload_path,
        null=True,
        blank=True,
        help_text='The lab report for this soil test'
    )
    report_from_analysis = models.FileField(
        upload_to=get_file_upload_path,
        null=True,
        blank=True,
        help_text='The analysis of the lab report'
    )
    
    def __str__(self):
        return f'{self.group} - {self.sample_date}'
    
    class Meta:
        ordering = ['sample_date']
        verbose_name = "Soil Test"
        verbose_name_plural = "Soil Tests"

class AmmendmentRecommendations(models.Model):
    soil_test = models.ForeignKey(
        SoilTest,
        on_delete=models.CASCADE,
        help_text='The soil test this ammendment recommendations belongs to'
    )
    foliar_drench_recipe = models.ForeignKey(
        FoliarDrenchRecipe,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The foliar drench recipe this ammendment recommendations belongs to'
    )
    name = models.CharField(
        max_length=100,
        help_text='The name of the ammendment'
    )
    notes = models.TextField(
        null=True,
        blank=True,
        help_text='Notes about the ammendment'
    )
    square_feet_from_analysis = models.DecimalField(
        validators=[MinValueValidator(1)],
        max_digits=10,
        decimal_places=2,
        help_text='The square footage of the ammendment from analysis'
    )
    bed_width = models.DecimalField(
        validators=[MinValueValidator(1)],
        max_digits=10,
        decimal_places=2,
        default=36,
        help_text='The width of the bed in inches'
    )
    bed_length = models.DecimalField(
        validators=[MinValueValidator(1)],
        max_digits=10,
        decimal_places=2,
        default=120,
        help_text='The length of the bed in feet'
    )
    number_of_beds = models.IntegerField(
        validators=[MinValueValidator(1)],
        default=1,
        help_text='The number of beds'
    )
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Ammendment Recommendation"
        verbose_name_plural = "Ammendment Recommendations"

class AmmendmentItem(models.Model):
    ammendment_recommendation = models.ForeignKey(
        AmmendmentRecommendations,
        on_delete=models.CASCADE,
        help_text='The ammendment recommendation this item belongs to'
    )
    name = models.CharField(
        max_length=100,
        help_text='The name of the ammendment item'
    )
    notes = models.TextField(
        null=True,
        blank=True,
        help_text='Notes about the ammendment item'
    ) 
    source_of_amendment = models.CharField(
        null=True,
        blank=True,
        max_length=100,
        help_text='The source of the ammendment item'
    )
    quantity = models.FloatField(        
        help_text='The quantity of the ammendment item'
    )
    unit = models.CharField(
        max_length=100,
        choices=ProductUnits.choices,
        default=ProductUnits.POUND,
        help_text='The unit of the ammendment item'
    )
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Ammendment Item"
        verbose_name_plural = "Ammendment Items"
        