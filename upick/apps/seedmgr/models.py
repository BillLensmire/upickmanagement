from django.db import models
from django.contrib.auth.models import User, Group
from django.core.validators import MinValueValidator, MaxValueValidator
from django.urls import reverse
from apps.plants.models import Variety
import uuid
from datetime import date


class SeedSavingRecord(models.Model):
    """Main model for tracking seed saving records by year"""
    
    # Seed type choices based on common categories
    SEED_TYPE_CHOICES = [
        ('VEGETABLE', 'Vegetable'),
        ('FLOWER', 'Flower'),
        ('FRUIT', 'Fruit'),
        ('HERB', 'Herb'),
        ('GRAIN', 'Grain'),
        ('LEGUME', 'Legume'),
        ('ROOT', 'Root Vegetable'),
        ('LEAFY', 'Leafy Green'),
        ('OTHER', 'Other'),
    ]
    
    # Pollination type choices
    POLLINATION_CHOICES = [
        ('OPEN', 'Open-Pollinated'),
        ('HEIRLOOM', 'Heirloom'),
        ('HYBRID', 'Hybrid (F1)'),
        ('UNKNOWN', 'Unknown'),
    ]
    
    # Storage condition choices
    STORAGE_CONDITION_CHOICES = [
        ('EXCELLENT', 'Excellent (Cool, Dry, Dark)'),
        ('GOOD', 'Good (Room Temperature, Dry)'),
        ('FAIR', 'Fair (Some Temperature/Humidity Variation)'),
        ('POOR', 'Poor (Warm/Humid Conditions)'),
    ]
    
    # Viability status choices
    VIABILITY_STATUS_CHOICES = [
        ('UNTESTED', 'Untested'),
        ('EXCELLENT', 'Excellent (90%+)'),
        ('GOOD', 'Good (70-89%)'),
        ('FAIR', 'Fair (50-69%)'),
        ('POOR', 'Poor (<50%)'),
        ('FAILED', 'Failed (0%)'),
    ]
    
    # Basic identification
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        help_text='The group this seed saving record belongs to'
    )
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='seed_records')
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    
    # Core seed information
    variety = models.ForeignKey(
        Variety,
        on_delete=models.CASCADE,
        help_text="Select the variety for this seed saving record"
    )
    # Keep variety_name as optional override for custom naming
    variety_name_override = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        help_text="Optional: Override the variety name (e.g., for specific selections or custom names)"
    )
    scientific_name = models.CharField(
        max_length=150,
        blank=True,
        null=True,
        help_text="Scientific/botanical name if known"
    )
    seed_type = models.CharField(
        max_length=20,
        choices=SEED_TYPE_CHOICES,
        help_text="General category of plant"
    )
    pollination_type = models.CharField(
        max_length=20,
        choices=POLLINATION_CHOICES,
        default='UNKNOWN',
        help_text="Type of pollination - important for seed saving success"
    )
    
    # Harvest and collection details
    harvest_year = models.PositiveIntegerField(
        validators=[MinValueValidator(1900), MaxValueValidator(2100)],
        help_text="Year the seeds were harvested"
    )
    harvest_date = models.DateField(
        null=True,
        blank=True,
        help_text="Specific date seeds were collected"
    )
    harvest_location = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        help_text="Where the seeds were harvested (garden bed, greenhouse, etc.)"
    )
    
    # Source and lineage tracking
    seed_source = models.TextField(
        blank=True,
        null=True,
        help_text="Where did these seeds originally come from? (company, friend, previous generation, etc.)"
    )
    parent_generation = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='offspring_generations',
        help_text="Link to the previous generation if this is from saved seeds"
    )
    generation_number = models.PositiveIntegerField(
        default=1,
        help_text="Which generation of seed saving is this? (1 = first generation saved)"
    )
    
    # Plant performance and selection notes
    plant_performance_notes = models.TextField(
        blank=True,
        null=True,
        help_text="Notes about how the parent plants performed (yield, disease resistance, flavor, etc.)"
    )
    selection_criteria = models.TextField(
        blank=True,
        null=True,
        help_text="Why were these specific plants chosen for seed saving?"
    )
    fruit_history = models.TextField(
        blank=True,
        null=True,
        help_text="History and characteristics of the fruit/produce that produced these seeds"
    )
    
    # Seed processing and storage
    processing_method = models.TextField(
        blank=True,
        null=True,
        help_text="How were the seeds processed? (fermentation, drying method, cleaning, etc.)"
    )
    processing_date = models.DateField(
        null=True,
        blank=True,
        help_text="When were the seeds processed and prepared for storage?"
    )
    storage_method = models.TextField(
        blank=True,
        null=True,
        help_text="How are the seeds stored? (containers, desiccants, temperature, etc.)"
    )
    storage_location = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        help_text="Where are the seeds stored? (refrigerator, freezer, cool closet, etc.)"
    )
    storage_condition = models.CharField(
        max_length=20,
        choices=STORAGE_CONDITION_CHOICES,
        default='GOOD',
        help_text="Overall assessment of storage conditions"
    )
    
    # Quantity and viability
    estimated_seed_count = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Approximate number of seeds saved"
    )
    weight_grams = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Weight of seeds in grams"
    )
    
    # Viability testing
    last_viability_test_date = models.DateField(
        null=True,
        blank=True,
        help_text="When was the last germination test performed?"
    )
    last_viability_percentage = models.PositiveIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Percentage of seeds that germinated in last test"
    )
    viability_status = models.CharField(
        max_length=20,
        choices=VIABILITY_STATUS_CHOICES,
        default='UNTESTED',
        help_text="Current assessment of seed viability"
    )
    
    # Additional notes and observations
    general_notes = models.TextField(
        blank=True,
        null=True,
        help_text="Any additional notes, observations, or reminders"
    )
    
    # Cross-pollination and isolation notes
    isolation_method = models.TextField(
        blank=True,
        null=True,
        help_text="How were plants isolated to prevent cross-pollination?"
    )
    potential_crosses = models.TextField(
        blank=True,
        null=True,
        help_text="Any concerns about potential cross-pollination with other varieties?"
    )
    
    # QR Code and label information
    qr_code_data = models.TextField(
        blank=True,
        null=True,
        help_text="Data encoded in QR code (typically the URL to view this record)"
    )
    label_printed = models.BooleanField(
        default=False,
        help_text="Has a label been printed for this seed batch?"
    )
    label_printed_date = models.DateField(
        null=True,
        blank=True,
        help_text="When was the label printed?"
    )
    
    class Meta:
        ordering = ['-harvest_year', '-harvest_date', 'variety__variety_name']
        verbose_name = 'Seed Saving Record'
        verbose_name_plural = 'Seed Saving Records'
    
    def __str__(self):
        display_name = self.variety_name_override or self.variety.variety_name
        return f"{display_name} ({self.harvest_year})"
    
    @property
    def display_variety_name(self):
        """Get the display name for the variety (override or actual variety name)"""
        return self.variety_name_override or self.variety.variety_name
    
    @property
    def common_name(self):
        """Get the common name from the related plant"""
        return self.variety.variety_plant.name if self.variety.variety_plant else 'Unknown'
    
    def get_absolute_url(self):
        return reverse('seedmgr:detail', kwargs={'pk': self.pk})
    
    def get_qr_url(self):
        """Generate the URL that should be encoded in the QR code"""
        # This will need to be updated with your actual domain
        return f"https://your-domain.com{self.get_absolute_url()}"
    
    @property
    def age_in_years(self):
        """Calculate how old the seeds are"""
        current_year = date.today().year
        return current_year - self.harvest_year
    
    @property
    def needs_viability_test(self):
        """Determine if seeds need a viability test based on age and last test"""
        if not self.last_viability_test_date:
            return self.age_in_years >= 1
        
        # Test annually for seeds over 2 years old
        if self.age_in_years >= 2:
            days_since_test = (date.today() - self.last_viability_test_date).days
            return days_since_test > 365
        
        return False


class SeedImage(models.Model):
    """Model for storing images related to seed saving records"""
    
    IMAGE_TYPE_CHOICES = [
        ('SEED', 'Seeds'),
        ('PLANT', 'Parent Plant'),
        ('FRUIT', 'Fruit/Produce'),
        ('FLOWER', 'Flowers'),
        ('HARVEST', 'Harvest Process'),
        ('PROCESSING', 'Seed Processing'),
        ('STORAGE', 'Storage Setup'),
        ('LABEL', 'Seed Label'),
        ('OTHER', 'Other'),
    ]
    
    seed_record = models.ForeignKey(
        SeedSavingRecord,
        on_delete=models.CASCADE,
        related_name='images'
    )
    image = models.ImageField(
        upload_to='seed_images/%Y/%m/',
        help_text="Upload an image related to this seed saving record"
    )
    image_type = models.CharField(
        max_length=20,
        choices=IMAGE_TYPE_CHOICES,
        default='SEED',
        help_text="What does this image show?"
    )
    caption = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        help_text="Brief description of the image"
    )
    taken_date = models.DateField(
        null=True,
        blank=True,
        help_text="When was this photo taken?"
    )
    uploaded_date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-taken_date', '-uploaded_date']
        verbose_name = 'Seed Image'
        verbose_name_plural = 'Seed Images'
    
    def __str__(self):
        return f"{self.seed_record.display_variety_name} - {self.get_image_type_display()}"


class ViabilityTest(models.Model):
    """Model for tracking germination/viability tests over time"""
    
    seed_record = models.ForeignKey(
        SeedSavingRecord,
        on_delete=models.CASCADE,
        related_name='viability_tests'
    )
    test_date = models.DateField(
        help_text="Date the germination test was started"
    )
    seeds_tested = models.PositiveIntegerField(
        help_text="Number of seeds used in the test"
    )
    seeds_germinated = models.PositiveIntegerField(
        help_text="Number of seeds that successfully germinated"
    )
    test_method = models.TextField(
        blank=True,
        null=True,
        help_text="Method used for testing (paper towel, soil, etc.)"
    )
    test_conditions = models.TextField(
        blank=True,
        null=True,
        help_text="Temperature, humidity, and other test conditions"
    )
    days_to_germination = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Average days for seeds to germinate"
    )
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Additional observations about the test"
    )
    created_date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-test_date']
        verbose_name = 'Viability Test'
        verbose_name_plural = 'Viability Tests'
    
    def __str__(self):
        return f"{self.seed_record.display_variety_name} - {self.test_date} ({self.germination_percentage}%)"
    
    @property
    def germination_percentage(self):
        """Calculate germination percentage"""
        if self.seeds_tested == 0:
            return 0
        return round((self.seeds_germinated / self.seeds_tested) * 100, 1)
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update the parent seed record with latest test results
        self.seed_record.last_viability_test_date = self.test_date
        self.seed_record.last_viability_percentage = self.germination_percentage
        
        # Update viability status based on percentage
        if self.germination_percentage >= 90:
            self.seed_record.viability_status = 'EXCELLENT'
        elif self.germination_percentage >= 70:
            self.seed_record.viability_status = 'GOOD'
        elif self.germination_percentage >= 50:
            self.seed_record.viability_status = 'FAIR'
        elif self.germination_percentage > 0:
            self.seed_record.viability_status = 'POOR'
        else:
            self.seed_record.viability_status = 'FAILED'
        
        self.seed_record.save()
