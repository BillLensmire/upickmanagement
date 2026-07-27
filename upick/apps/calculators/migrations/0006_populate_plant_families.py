from django.db import migrations


def populate_plant_families(apps, schema_editor):
    """Create PlantFamily records for each group and migrate existing data."""
    PlantFamily = apps.get_model('calculators', 'PlantFamily')
    CoverCropSeed = apps.get_model('calculators', 'CoverCropSeed')
    Group = apps.get_model('auth', 'Group')
    
    # Top 10 most diverse plant families commonly used in cover crops
    families_data = [
        {'name': 'Fabaceae', 'common_name': 'Pea/Legume family', 'description': 'Nitrogen-fixing legumes including clovers, vetches, peas, and beans. Excellent for adding nitrogen to soil.'},
        {'name': 'Brassicaceae', 'common_name': 'Mustard family', 'description': 'Includes mustards, radishes, and turnips. Good for breaking up compacted soil and biofumigation.'},
        {'name': 'Poaceae', 'common_name': 'Grass family', 'description': 'Includes cereal grains like rye, wheat, oats, and annual grasses. Excellent for erosion control and biomass.'},
        {'name': 'Asteraceae', 'common_name': 'Sunflower/Aster family', 'description': 'Includes sunflowers, buckwheat, and marigolds. Good for attracting pollinators and breaking up soil.'},
        {'name': 'Polygonaceae', 'common_name': 'Buckwheat family', 'description': 'Includes buckwheat and sorrel. Quick-growing, good for smothering weeds and attracting beneficial insects.'},
        {'name': 'Boraginaceae', 'common_name': 'Borage family', 'description': 'Includes phacelia and borage. Excellent for attracting pollinators and beneficial insects.'},
        {'name': 'Amaranthaceae', 'common_name': 'Amaranth family', 'description': 'Includes amaranth, pigweed, and quinoa. Deep-rooted, good for nutrient cycling.'},
        {'name': 'Chenopodiaceae', 'common_name': 'Goosefoot family', 'description': 'Often merged into Amaranthaceae. Includes beets, spinach, and lamb\'s quarters. Salt-tolerant.'},
        {'name': 'Cucurbitaceae', 'common_name': 'Gourd/Cucumber family', 'description': 'Includes squashes, pumpkins, and cucumbers. Large leaves provide good ground cover.'},
        {'name': 'Solanaceae', 'common_name': 'Nightshade family', 'description': 'Includes tomatoes, peppers, and potatoes. Not typically used as cover crops but important for rotation planning.'},
    ]
    
    # Create families for each group
    for group in Group.objects.all():
        family_map = {}
        for family_data in families_data:
            pf = PlantFamily.objects.create(
                group=group,
                name=family_data['name'],
                common_name=family_data['common_name'],
                description=family_data['description'],
                is_active=True
            )
            family_map[family_data['name']] = pf
        
        # Migrate existing seeds - match old family name to new PlantFamily
        for seed in CoverCropSeed.objects.filter(group=group):
            if seed.plant_family_old:
                family_name = seed.plant_family_old.strip()
                # Try exact match first
                if family_name in family_map:
                    seed.plant_family = family_map[family_name]
                    seed.save(update_fields=['plant_family'])
                else:
                    # Try partial match (e.g., "Poaceae (Grass)" -> "Poaceae")
                    for name, pf in family_map.items():
                        if name in family_name or family_name.startswith(name):
                            seed.plant_family = pf
                            seed.save(update_fields=['plant_family'])
                            break


class Migration(migrations.Migration):
    dependencies = [
        ('calculators', '0005_plant_family_migration'),
    ]

    operations = [
        migrations.RunPython(populate_plant_families, migrations.RunPython.noop),
    ]
