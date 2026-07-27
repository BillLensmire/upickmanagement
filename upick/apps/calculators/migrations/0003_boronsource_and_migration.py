from django.db import migrations, models
import django.db.models.deletion


def migrate_boron_sources(apps, schema_editor):
    """Create BoronSource records and update existing calculations."""
    BoronSource = apps.get_model('calculators', 'BoronSource')
    BoronCalculation = apps.get_model('calculators', 'BoronCalculation')
    SoilBoronCalculation = apps.get_model('calculators', 'SoilBoronCalculation')
    Group = apps.get_model('auth', 'Group')

    # Collect all groups that have calculations
    group_ids = set()
    for calc in BoronCalculation.objects.all():
        group_ids.add(calc.group_id)
    for calc in SoilBoronCalculation.objects.all():
        group_ids.add(calc.group_id)

    # Also add all existing groups so they have boron sources available
    for group in Group.objects.all():
        group_ids.add(group.id)

    # Create default BoronSource entries for each group
    for group_id in group_ids:
        borax, _ = BoronSource.objects.get_or_create(
            group_id=group_id,
            name='Borax',
            defaults={'boron_percentage': 11.3, 'description': 'Borax (Na2B4O7·10H2O)', 'is_active': True}
        )
        solubor, _ = BoronSource.objects.get_or_create(
            group_id=group_id,
            name='Solubor',
            defaults={'boron_percentage': 20.5, 'description': 'Solubor (Na2B8O13·4H2O)', 'is_active': True}
        )

        # Update BoronCalculation records
        for calc in BoronCalculation.objects.filter(group_id=group_id):
            old_val = calc.boron_source_old
            if old_val == 'borax':
                calc.boron_source_new = borax
                calc.boron_source_name = 'Borax'
                calc.boron_source_percentage = 11.3
            elif old_val == 'solubor':
                calc.boron_source_new = solubor
                calc.boron_source_name = 'Solubor'
                calc.boron_source_percentage = 20.5
            calc.save()

        # Update SoilBoronCalculation records
        for calc in SoilBoronCalculation.objects.filter(group_id=group_id):
            old_val = calc.boron_source_old
            if old_val == 'borax':
                calc.boron_source_new = borax
                calc.boron_source_name = 'Borax'
                calc.boron_source_percentage = 11.3
            elif old_val == 'solubor':
                calc.boron_source_new = solubor
                calc.boron_source_name = 'Solubor'
                calc.boron_source_percentage = 20.5
            calc.save()


class Migration(migrations.Migration):

    dependencies = [
        ('auth', '0012_alter_user_first_name_max_length'),
        ('calculators', '0002_soilboroncalculation_target_boron_ppm'),
    ]

    operations = [
        # Step 1: Create BoronSource model
        migrations.CreateModel(
            name='BoronSource',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(help_text='Name of the boron source (e.g., Borax, Solubor)', max_length=100)),
                ('boron_percentage', models.DecimalField(decimal_places=2, help_text='Percentage of elemental boron (e.g., 11.3 for Borax)', max_digits=5)),
                ('description', models.TextField(blank=True, null=True)),
                ('is_active', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('group', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='boron_sources', to='auth.group')),
            ],
            options={
                'verbose_name': 'Boron Source',
                'verbose_name_plural': 'Boron Sources',
                'ordering': ['name'],
                'unique_together': {('group', 'name')},
            },
        ),

        # Step 2: Add snapshot fields to BoronCalculation
        migrations.AddField(
            model_name='boroncalculation',
            name='boron_source_name',
            field=models.CharField(blank=True, help_text='Boron source name at time of calculation', max_length=100),
        ),
        migrations.AddField(
            model_name='boroncalculation',
            name='boron_source_percentage',
            field=models.DecimalField(blank=True, decimal_places=2, help_text='Boron percentage at time of calculation', max_digits=5, null=True),
        ),

        # Step 3: Add snapshot fields to SoilBoronCalculation
        migrations.AddField(
            model_name='soilboroncalculation',
            name='boron_source_name',
            field=models.CharField(blank=True, help_text='Boron source name at time of calculation', max_length=100),
        ),
        migrations.AddField(
            model_name='soilboroncalculation',
            name='boron_source_percentage',
            field=models.DecimalField(blank=True, decimal_places=2, help_text='Boron percentage at time of calculation', max_digits=5, null=True),
        ),

        # Step 4: Rename old boron_source CharField to boron_source_old
        migrations.RenameField(
            model_name='boroncalculation',
            old_name='boron_source',
            new_name='boron_source_old',
        ),
        migrations.RenameField(
            model_name='soilboroncalculation',
            old_name='boron_source',
            new_name='boron_source_old',
        ),

        # Step 5: Add new FK field as boron_source_new (nullable)
        migrations.AddField(
            model_name='boroncalculation',
            name='boron_source_new',
            field=models.ForeignKey(help_text='Boron source material', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='boron_calculations', to='calculators.boronsource'),
        ),
        migrations.AddField(
            model_name='soilboroncalculation',
            name='boron_source_new',
            field=models.ForeignKey(help_text='Boron source material', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='soil_boron_calculations', to='calculators.boronsource'),
        ),

        # Step 6: Data migration - create BoronSource entries and link existing calcs
        migrations.RunPython(migrate_boron_sources, migrations.RunPython.noop),

        # Step 7: Remove old CharField
        migrations.RemoveField(
            model_name='boroncalculation',
            name='boron_source_old',
        ),
        migrations.RemoveField(
            model_name='soilboroncalculation',
            name='boron_source_old',
        ),

        # Step 8: Rename new FK field to boron_source
        migrations.RenameField(
            model_name='boroncalculation',
            old_name='boron_source_new',
            new_name='boron_source',
        ),
        migrations.RenameField(
            model_name='soilboroncalculation',
            old_name='boron_source_new',
            new_name='boron_source',
        ),
    ]
