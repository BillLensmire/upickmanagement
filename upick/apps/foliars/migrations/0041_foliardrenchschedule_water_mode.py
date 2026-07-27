from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('foliars', '0040_add_ml_per_gallon_to_recipe_item'),
    ]

    operations = [
        migrations.AddField(
            model_name='foliardrenchschedule',
            name='water_mode',
            field=models.CharField(
                choices=[('PER_ACRE', 'Water Per Acre (gallons)'), ('USE_APPLICATOR', 'Use Applicator Capacity')],
                default='PER_ACRE',
                help_text='Water calculation mode for this schedule',
                max_length=20,
            ),
        ),
    ]
