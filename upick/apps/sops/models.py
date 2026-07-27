from django.db import models
from django.core.validators import FileExtensionValidator, MinValueValidator
from django.contrib.auth.models import Group, User
from apps.common.utils import get_photo_user_dir, get_file_user_dir, get_video_user_dir
from apps.plants.models import Plant, Variety
from apps.cpoi.models import PlantType as CPOIPlantType, CriticalPointInfluence, GrowthPhase
from apps.perennialplants.models import PerennialPlant

def get_photo_upload_path(instance, filename):
    return get_photo_user_dir('sop_photos',filename)

def get_file_upload_path(instance, filename):
    return get_file_user_dir('sop_files',filename)

def get_video_upload_path(instance, filename):
    return get_video_user_dir('sop_videos',filename)

# Create your models here.
class StandardOperationProcedure(models.Model):
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this SOP belongs to'
    )
    SOP_CATEGORY_CHOICES = [
        ('SOIL_PREP', 'Soil Prep'),
        ('IRRIGATION', 'Irrigation'),
        ('FOLIAR', 'Foliar'),
        ('INDOOR_SEED_PLANTING', 'Indoor Seed Planting'),
        ('OUTDOOR_SEED_PLANTING', 'Outdoor Seed Planting'),
        ('TRANSPLANTING', 'Transplanting'),
        ('GROWING', 'Growing'),
        ('HARVESTING', 'Harvesting'),
        ('STORAGE', 'Storage'),
        ('PROCESSING', 'Processing'),
        ('PACKING', 'Packing'),
        ('SHIPPING', 'Shipping'),
        ('RECEIVING', 'Receiving'),
        ('OTHER', 'Other'),
    ]
    title = models.CharField(
        max_length=255,
        help_text='The title of the SOP'
    )
    description = models.TextField()
    category = models.CharField(
        max_length=255,
        choices=SOP_CATEGORY_CHOICES,
        default='OTHER'
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The user who created this SOP'
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        auto_now=True
    )
    
    def __str__(self):
        return self.title
    
    class Meta:
        verbose_name = 'Standard Operation Procedure'
        verbose_name_plural = 'Standard Operation Procedures'

class SopMaterials(models.Model):
    SOP_MATERIAL_CATEGORY_CHOICES = [
        ('SEED', 'Seed'),
        ('FERTILIZER', 'Fertilizer'),
        ('TOOLS', 'Tools'),
        ('FOLIAR', 'Foliar')
    ]
    SOP_MATERIAL_UNIT_CHOICES = [
        ('G', 'Grams'),
        ('ML', 'Milliliters'),
        ('L', 'Liters'),
        ('KG', 'Kilograms'),
        ('T', 'Tons'),
        ('P', 'Pounds'),
        ('OZ', 'Ounces')
    ]
    name = models.CharField(
        max_length=255,
        help_text='The name of the material'
    )
    category = models.CharField(
        max_length=20,
        choices=SOP_MATERIAL_CATEGORY_CHOICES
    )
    quantity = models.IntegerField()
    unit = models.CharField(
        max_length=20,
        choices=SOP_MATERIAL_UNIT_CHOICES
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        auto_now=True
    )
    
    def __str__(self):
        return f'{self.name}'
    
    class Meta:
        verbose_name = 'SOP Material'
        verbose_name_plural = 'SOP Materials'

class SopEquipment(models.Model):
    name = models.CharField(
        max_length=255,
        help_text='The name of the equipment'
    )
    quantity = models.IntegerField()
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        auto_now=True
    )
    
    def __str__(self):
        return f'{self.name}'
    
    class Meta:
        verbose_name = 'SOP Equipment'
        verbose_name_plural = 'SOP Equipments'

class SopSteps(models.Model):
    standard_operation_procedure = models.ForeignKey(
        StandardOperationProcedure,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='steps'
    )
    materials = models.ManyToManyField(
        SopMaterials,
        related_name='stepmaterials'
    )
    equipment = models.ManyToManyField(
        SopEquipment,
        related_name='stepequipment'
    )
    
    step_number = models.IntegerField()
    instruction = models.TextField()
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        auto_now=True
    )
    
    def __str__(self):
        return f'{self.standard_operation_procedure.title} - Step {self.step_number}'
    
    class Meta:
        verbose_name = 'SOP Step'
        verbose_name_plural = 'SOP Steps'

class SopStepPhoto(models.Model):
    sop_step = models.ForeignKey(
        SopSteps,
        on_delete=models.CASCADE,
        related_name='photos'
    )
    photo = models.ImageField(
        upload_to=get_photo_upload_path, 
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp'])]
    )
    description = models.TextField()
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        auto_now=True
    )
    
    def __str__(self):
        return f'{self.sop_step} - {self.photo}'
    
    class Meta:
        verbose_name = 'SOP Step Photo'
        verbose_name_plural = 'SOP Step Photos'


class SopStepFile(models.Model):
    sop_step = models.ForeignKey(
        SopSteps,
        on_delete=models.CASCADE,
        related_name='files'
    )
    file = models.FileField(
        upload_to=get_file_upload_path, 
        validators=[FileExtensionValidator(['pdf', 'doc', 'docx', 'txt', 'csv', 'xls', 'xlsx'])]
    )
    description = models.TextField()
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        auto_now=True
    )
    
    def __str__(self):
        return f'{self.sop_step} - {self.file}'
    
    class Meta:
        verbose_name = 'SOP Step File'
        verbose_name_plural = 'SOP Step Files'

class SopStepVideo(models.Model):
    sop_step = models.ForeignKey(
        SopSteps,
        on_delete=models.CASCADE,
        related_name='videos',
        null=True,
        blank=True
    )
    video = models.FileField(
        upload_to=get_video_upload_path, 
        validators=[FileExtensionValidator(['mp4', 'webm', 'ogg'])]
    )
    description = models.TextField()
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        auto_now=True
    )
    
    def __str__(self):
        return f'{self.sop_step} - {self.video}'
    
    class Meta:
        verbose_name = 'SOP Step Video'
        verbose_name_plural = 'SOP Step Videos'

class SopTasks(models.Model):
    SOP_TASK_CHOICES = [
        ('PENDING', 'Pending'),
        ('DELAYED', 'Delayed'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed')
    ]
    sop_step = models.ForeignKey(
        SopSteps,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='tasks'
    )
    materials = models.ManyToManyField(
        SopMaterials,
        related_name='taskmaterials'
    )
    equipment = models.ManyToManyField(
        SopEquipment,
        related_name='taskequipment'
    )
    
    task_name = models.CharField(
        max_length=255,
        help_text='The name of the task'
    )
    assign_to = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='assigned_tasks'
    )
    plant = models.ForeignKey(
        Plant,
        on_delete=models.CASCADE,
        related_name='tasks',
        null=True,
        blank=True
    )
    due_date = models.DateField(
        help_text='The due date of the task'
    )
    status = models.CharField(
        max_length=20,
        choices=SOP_TASK_CHOICES
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        auto_now=True
    )
    
    def __str__(self):
        return f'{self.sop_step} - {self.task_name}'
    
    class Meta:
        verbose_name = 'SOP Task'
        verbose_name_plural = 'SOP Tasks'

class SopIrrigation(models.Model):
    sop_step = models.ForeignKey(
        SopSteps,
        on_delete=models.CASCADE,
        related_name='irrigations',
        null=True,
        blank=True
    )
    plant = models.ForeignKey(
        Plant,
        on_delete=models.CASCADE,
        related_name='irrigations',
        null=True,
        blank=True
    )
    zone = models.CharField(
        max_length=255,
        help_text='The zone of the plant'
    )
    duration = models.IntegerField(
        help_text='The duration of the irrigation'
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        auto_now=True
    )
    
    def __str__(self):
        return f'{self.sop_step} - {self.plant}'
    
    class Meta:
        verbose_name = 'SOP Irrigation'
        verbose_name_plural = 'SOP Irrigations'


# ============================================================================
# SGOP - Standard Growing Operating Procedures
# Links growing procedures to CPOI stages and plant lifecycle
# ============================================================================

class StandardGrowingProcedure(models.Model):
    """
    Standard Growing Operating Procedure (SGOP) - A comprehensive growing guide
    for a specific plant from seed to harvest (and year-to-year for perennials)
    """
    PLANT_TYPE_CHOICES = [
        ('ANNUAL', 'Annual'),
        ('PERENNIAL', 'Perennial'),
        ('BIENNIAL', 'Biennial'),
    ]
    
    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('REVIEW', 'Under Review'),
        ('ACTIVE', 'Active'),
        ('ARCHIVED', 'Archived'),
    ]
    
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='The group this SGOP belongs to'
    )
    title = models.CharField(
        max_length=255,
        help_text='Title of the SGOP (e.g., "Tomato Growing Guide 2024")'
    )
    description = models.TextField(
        help_text='Overview description of this growing procedure'
    )
    plant_type = models.CharField(
        max_length=20,
        choices=PLANT_TYPE_CHOICES,
        default='ANNUAL'
    )
    # Link to annual plant
    plant = models.ForeignKey(
        Plant,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='sgops',
        help_text='The annual plant this SGOP is for'
    )
    # Link to specific variety
    variety = models.ForeignKey(
        Variety,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sgops',
        help_text='Specific variety (optional)'
    )
    # Link to perennial plant
    perennial_plant = models.ForeignKey(
        PerennialPlant,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='sgops',
        help_text='The perennial plant this SGOP is for'
    )
    # Link to CPOI plant type for mineral guidance
    cpoi_plant_type = models.ForeignKey(
        CPOIPlantType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sgops',
        help_text='CPOI plant type for mineral timing guidance'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='DRAFT'
    )
    version = models.CharField(
        max_length=20,
        default='1.0',
        help_text='Version number of this SGOP'
    )
    # Growing season info
    growing_season_start = models.DateField(
        null=True,
        blank=True,
        help_text='Typical start of growing season'
    )
    growing_season_end = models.DateField(
        null=True,
        blank=True,
        help_text='Typical end of growing season'
    )
    # Key success factors
    key_success_factors = models.TextField(
        blank=True,
        null=True,
        help_text='Critical factors for successful growing'
    )
    common_problems = models.TextField(
        blank=True,
        null=True,
        help_text='Common problems and how to address them'
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sgops_created'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        if self.plant:
            return f"{self.title} - {self.plant.name}"
        elif self.perennial_plant:
            return f"{self.title} - {self.perennial_plant.name}"
        return self.title
    
    class Meta:
        verbose_name = 'Standard Growing Procedure'
        verbose_name_plural = 'Standard Growing Procedures'
        ordering = ['title']


class SGOPPhase(models.Model):
    """
    A phase/stage within an SGOP - maps to plant lifecycle stages
    and can link to CPOI critical points
    """
    PHASE_TYPE_CHOICES = [
        ('SEED_STARTING', 'Seed Starting'),
        ('GERMINATION', 'Germination'),
        ('SEEDLING', 'Seedling Care'),
        ('TRANSPLANTING', 'Transplanting'),
        ('VEGETATIVE', 'Vegetative Growth'),
        ('FLOWERING', 'Flowering'),
        ('FRUIT_SET', 'Fruit Set'),
        ('FRUIT_DEVELOPMENT', 'Fruit Development'),
        ('HARVEST', 'Harvest'),
        ('POST_HARVEST', 'Post Harvest'),
        ('DORMANCY', 'Dormancy (Perennials)'),
        ('SPRING_CARE', 'Spring Care (Perennials)'),
        ('SUMMER_CARE', 'Summer Care (Perennials)'),
        ('FALL_CARE', 'Fall Care (Perennials)'),
        ('WINTER_CARE', 'Winter Care (Perennials)'),
        ('PRUNING', 'Pruning'),
        ('OTHER', 'Other'),
    ]
    
    sgop = models.ForeignKey(
        StandardGrowingProcedure,
        on_delete=models.CASCADE,
        related_name='phases'
    )
    name = models.CharField(
        max_length=200,
        help_text='Name of this phase'
    )
    phase_type = models.CharField(
        max_length=20,
        choices=PHASE_TYPE_CHOICES,
        default='OTHER'
    )
    description = models.TextField(
        help_text='Detailed description of this phase'
    )
    order = models.IntegerField(
        default=0,
        help_text='Display order for this phase'
    )
    # Timing - for annuals (days-based)
    days_from_start_low = models.IntegerField(
        null=True,
        blank=True,
        help_text='Start of this phase (days from planting/transplant)'
    )
    days_from_start_high = models.IntegerField(
        null=True,
        blank=True,
        help_text='End of this phase (days from planting/transplant)'
    )
    # Timing - for perennials (calendar-based)
    calendar_month_start = models.IntegerField(
        null=True,
        blank=True,
        help_text='Start month (1-12) for perennial phases'
    )
    calendar_month_end = models.IntegerField(
        null=True,
        blank=True,
        help_text='End month (1-12) for perennial phases'
    )
    # Link to CPOI critical point
    cpoi_stage = models.ForeignKey(
        CriticalPointInfluence,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sgop_phases',
        help_text='Linked CPOI stage for mineral timing'
    )
    # Link to growth phase
    growth_phase = models.ForeignKey(
        GrowthPhase,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sgop_phases',
        help_text='Linked growth phase (vegetative/reproductive)'
    )
    # Key actions summary
    key_actions = models.TextField(
        blank=True,
        null=True,
        help_text='Summary of key actions for this phase'
    )
    # Mineral focus from CPOI
    mineral_focus = models.TextField(
        blank=True,
        null=True,
        help_text='Key minerals to focus on during this phase'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.sgop.title} - {self.name}"
    
    def timing_display(self):
        """Return human-readable timing"""
        if self.days_from_start_low is not None:
            if self.days_from_start_low == self.days_from_start_high:
                return f"Day {self.days_from_start_low}"
            return f"Days {self.days_from_start_low}-{self.days_from_start_high}"
        elif self.calendar_month_start:
            months = ['', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                     'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
            if self.calendar_month_start == self.calendar_month_end:
                return months[self.calendar_month_start]
            return f"{months[self.calendar_month_start]} - {months[self.calendar_month_end]}"
        return "Not specified"
    
    class Meta:
        verbose_name = 'SGOP Phase'
        verbose_name_plural = 'SGOP Phases'
        ordering = ['sgop', 'order']


class SGOPStep(models.Model):
    """Individual step within an SGOP phase"""
    STEP_TYPE_CHOICES = [
        ('SOIL_PREP', 'Soil Preparation'),
        ('PLANTING', 'Planting'),
        ('WATERING', 'Watering'),
        ('FERTILIZING', 'Fertilizing'),
        ('FOLIAR', 'Foliar Application'),
        ('PEST_MGMT', 'Pest Management'),
        ('DISEASE_MGMT', 'Disease Management'),
        ('PRUNING', 'Pruning'),
        ('TRAINING', 'Training/Trellising'),
        ('MONITORING', 'Monitoring/Observation'),
        ('HARVEST', 'Harvesting'),
        ('RECORD', 'Record Keeping'),
        ('OTHER', 'Other'),
    ]
    
    phase = models.ForeignKey(
        SGOPPhase,
        on_delete=models.CASCADE,
        related_name='steps'
    )
    step_number = models.IntegerField(
        help_text='Order of this step within the phase'
    )
    title = models.CharField(
        max_length=255,
        help_text='Brief title for this step'
    )
    step_type = models.CharField(
        max_length=20,
        choices=STEP_TYPE_CHOICES,
        default='OTHER'
    )
    instruction = models.TextField(
        help_text='Detailed instructions for this step'
    )
    timing_notes = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text='When to perform this step (e.g., "Early morning", "Weekly")'
    )
    # Environmental conditions
    temperature_notes = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text='Temperature requirements/considerations'
    )
    weather_notes = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text='Weather considerations'
    )
    # Success criteria
    success_indicators = models.TextField(
        blank=True,
        null=True,
        help_text='How to know this step was successful'
    )
    warning_signs = models.TextField(
        blank=True,
        null=True,
        help_text='Warning signs to watch for'
    )
    # Link to existing SOP for detailed procedure
    linked_sop = models.ForeignKey(
        StandardOperationProcedure,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sgop_steps',
        help_text='Link to detailed SOP for this step'
    )
    is_critical = models.BooleanField(
        default=False,
        help_text='Is this a critical step that must not be skipped?'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.phase.name} - Step {self.step_number}: {self.title}"
    
    class Meta:
        verbose_name = 'SGOP Step'
        verbose_name_plural = 'SGOP Steps'
        ordering = ['phase', 'step_number']


class SGOPMineralApplication(models.Model):
    """Mineral/nutrient application record tied to SGOP phase"""
    APPLICATION_METHOD_CHOICES = [
        ('FOLIAR', 'Foliar Spray'),
        ('SOIL_DRENCH', 'Soil Drench'),
        ('FERTIGATION', 'Fertigation'),
        ('BROADCAST', 'Broadcast'),
        ('SIDE_DRESS', 'Side Dress'),
        ('SEED_TREATMENT', 'Seed Treatment'),
    ]
    
    phase = models.ForeignKey(
        SGOPPhase,
        on_delete=models.CASCADE,
        related_name='mineral_applications'
    )
    mineral_name = models.CharField(
        max_length=100,
        help_text='Name of mineral/nutrient'
    )
    application_method = models.CharField(
        max_length=20,
        choices=APPLICATION_METHOD_CHOICES,
        default='FOLIAR'
    )
    rate = models.CharField(
        max_length=100,
        help_text='Application rate (e.g., "2 oz/gallon")'
    )
    frequency = models.CharField(
        max_length=100,
        help_text='How often to apply (e.g., "Weekly", "Every 10 days")'
    )
    purpose = models.TextField(
        help_text='Why this mineral is applied at this stage'
    )
    source_product = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text='Product name/source for this mineral'
    )
    notes = models.TextField(
        blank=True,
        null=True,
        help_text='Additional notes'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.phase.name} - {self.mineral_name}"
    
    class Meta:
        verbose_name = 'SGOP Mineral Application'
        verbose_name_plural = 'SGOP Mineral Applications'
        ordering = ['phase', 'mineral_name']


class SGOPResearchLink(models.Model):
    """Links SGOP phases/steps to research entries for reference"""
    sgop = models.ForeignKey(
        StandardGrowingProcedure,
        on_delete=models.CASCADE,
        related_name='research_links'
    )
    phase = models.ForeignKey(
        SGOPPhase,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='research_links'
    )
    step = models.ForeignKey(
        SGOPStep,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='research_links'
    )
    # We'll import ResearchEntry via string reference to avoid circular import
    research_entry_id = models.IntegerField(
        help_text='ID of the linked research entry'
    )
    relevance_notes = models.TextField(
        blank=True,
        null=True,
        help_text='Why this research is relevant'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.sgop.title} - Research #{self.research_entry_id}"
    
    class Meta:
        verbose_name = 'SGOP Research Link'
        verbose_name_plural = 'SGOP Research Links'
