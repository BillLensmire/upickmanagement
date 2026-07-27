"""
Utility functions for importing CPOI data from text files.
"""
from django.contrib.auth.models import Group
from .models import PlantCategory, PlantType, CriticalPointInfluence


def import_annual_cpoi_data(user):
    """
    Import annual CPOI data from the Critcal_points_of_influence_annuals.txt file.
    Args:
        user: The user performing the import (used to get their group)
    Returns tuple of (created_count, updated_count, error_message).
    """
    try:
        # Get the user's group
        user_group = user.groups.first() if user.groups.exists() else None
        
        # Get or create Annual Plant category
        annual_category_single_harvest, _ = PlantCategory.objects.get_or_create(
            name="Annual Vegetables/Flowers - Single Crop",
            group=user_group,
            defaults={'description': "Annual plants grown from seed each season-Single Crop"}
        )
        annual_category_continous_harvest, _ = PlantCategory.objects.get_or_create(
            name="Annual Vegetables/Flowers - Continuous Crop",
            group=user_group,
            defaults={'description': "Annual plants grown from seed each season-Continuous Crop"}
        )
        annual_root_crops, _ = PlantCategory.objects.get_or_create(
            name="Annual Root Crops",
            group=user_group,
            defaults={'description': "Annual plants that produce edible roots or tubers"}
        )
        annual_leaf_crops, _ = PlantCategory.objects.get_or_create(
            name="Annual Leaf Crops",
            group=user_group,
            defaults={'description': "Annual plants that produce edible leaves (lettuce, kale, etc)"}
        )
        
        created_count = 0

        # Get plant type objects for CPOI creation
        tomato,created = PlantType.objects.get_or_create(name="Tomato", group=user_group, defaults={'category': annual_category_continous_harvest, 'description': ""})
        pepper,created = PlantType.objects.get_or_create(name="Pepper", group=user_group, defaults={'category': annual_category_continous_harvest, 'description': ""})
        cucumber,created = PlantType.objects.get_or_create(name="Cucumber", group=user_group, defaults={'category': annual_category_continous_harvest, 'description': ""})
        summer_squash,created = PlantType.objects.get_or_create(name="Summer Squash", group=user_group, defaults={'category': annual_category_continous_harvest, 'description': ""})
        winter_squash,created = PlantType.objects.get_or_create(name="Winter Squash", group=user_group, defaults={'category': annual_category_continous_harvest, 'description': ""})
        melon,created = PlantType.objects.get_or_create(name="Melon (Cantaloupe/Watermelon)", group=user_group, defaults={'category': annual_category_continous_harvest, 'description': ""})
        sweet_corn,created = PlantType.objects.get_or_create(name="Sweet Corn", group=user_group, defaults={'category': annual_category_single_harvest, 'description': ""})
        lettuce,created = PlantType.objects.get_or_create(name="Lettuce", group=user_group, defaults={'category': annual_leaf_crops, 'description': ""})
        brassicas,created = PlantType.objects.get_or_create(name="Brassicas (Broccoli/Cauliflower/Cabbage)", group=user_group, defaults={'category': annual_category_single_harvest, 'description': ""})
        carrot,created = PlantType.objects.get_or_create(name="Carrot", group=user_group, defaults={'category': annual_root_crops, 'description': ""})
        onion,created = PlantType.objects.get_or_create(name="Onion", group=user_group, defaults={'category': annual_root_crops, 'description': ""})
        potato,created = PlantType.objects.get_or_create(name="Potato", group=user_group, defaults={'category': annual_root_crops, 'description': ""})
        beet,created = PlantType.objects.get_or_create(name="Beet", group=user_group, defaults={'category': annual_root_crops, 'description': ""})
        sunflower,created = PlantType.objects.get_or_create(name="Sunflower", group=user_group, defaults={'category': annual_category_single_harvest, 'description': ""})
        
        # Delete existing CPOIs for annual plants to allow reimport (filtered by user's group)
        CriticalPointInfluence.objects.filter(plant_type__category=annual_category_continous_harvest, group=user_group).delete()
        CriticalPointInfluence.objects.filter(plant_type__category=annual_category_single_harvest, group=user_group).delete()
        CriticalPointInfluence.objects.filter(plant_type__category=annual_leaf_crops, group=user_group).delete()
        CriticalPointInfluence.objects.filter(plant_type__category=annual_root_crops, group=user_group).delete()
        
        # Annual CPOI data
        cpoi_data = [
            # Tomato
            (tomato, "Transplant & Establishment", 'DAYS', 0, 7, None, None, "from transplant", "P, Mn, Zn, Cu, Co, Fe", "Root recovery, establishment", 1),
            (tomato, "Bud Initiation", 'DAYS', 28, 35, None, None, "from transplant", "**Zn, Mn, B, P**, Ammonium (not Nitrate)", "Transition to reproductive phase - CRITICAL", 2),
            (tomato, "Bloom & Pollination", 'DAYS', 42, 49, None, None, "from transplant", "**Ca (CRITICAL)**, B, Mn", "Hormonal shift - determines fruit set success", 3),
            (tomato, "Cell Division", 'DAYS', 7, 14, None, None, "after fruit set", "**Ca (peak critical)**, B, Mn, P", "Determines final fruit size - prevents blossom end rot", 4),
            (tomato, "Fruit Fill", 'DAYS', 14, 35, None, None, "after fruit set", "K, P, Mg, Ca, S", "Fruit expansion", 5),
            (tomato, "Continuous Fruit Development", 'DAYS', 50, 120, None, None, "after fruit set", "Ca, B, Mn at each flush", "Multiple flushes of flowers/fruit", 6),
            
            # Pepper
            (pepper, "Transplant & Establishment", 'DAYS', 0, 7, None, None, "from transplant", "P, Mn, Zn, Cu, Co, Fe", "Root recovery, establishment", 1),
            (pepper, "Bud Initiation", 'DAYS', 28, 35, None, None, "from transplant", "**Zn, Mn, B, P**, Ammonium (not Nitrate)", "Transition to reproductive phase - CRITICAL", 2),
            (pepper, "Bloom & Pollination", 'DAYS', 42, 49, None, None, "from transplant", "**Ca (CRITICAL)**, B, Mn", "Hormonal shift - determines fruit set success", 3),
            (pepper, "Cell Division", 'DAYS', 7, 14, None, None, "after fruit set", "**Ca (peak critical)**, B, Mn, P", "Determines final fruit size - prevents blossom end rot", 4),
            (pepper, "Fruit Fill", 'DAYS', 14, 35, None, None, "after fruit set", "K, P, Mg, Ca, S", "Fruit expansion", 5),
            (pepper, "Continuous Fruit Development", 'DAYS', 50, 120, None, None, "after fruit set", "Ca, B, Mn at each flush", "Multiple flushes of flowers/fruit", 6),
            
            # Cucumber
            (cucumber, "Transplant & Establishment", 'DAYS', 21, 28, None, None, "from seeding", "P, Mn, Zn, Cu, Co, Fe", "Root recovery, establishment", 1),
            (cucumber, "Bud Initiation", 'DAYS', 35, 42, None, None, "from seeding", "N, Mg, Fe, Mn, P", "Bud Formation", 2),
            (cucumber, "Bloom & Pollination", 'DAYS', 35, 42, None, None, "from seeding", "**Ca, Zn, Mn, B**", "Female flowers open - pollination critical", 3),
            (cucumber, "Cell Division", 'DAYS', 42, 56, None, None, "from seeding", "**Ca (critical)**, B, Mn", "Rapid cell division, most plants 2 wks", 4),
            (cucumber, "Fruit Fill", 'DAYS', 7, 14, None, None, "from seeding", "Ca, K, P, Mg", "Fruit expansion to harvest size", 5),
            (cucumber, "Continuous Bloom/Cell Division/Fruit Fill", 'DAYS', 42, 84, None, None, "from seeding", "Maintain Ca, K, Mg, trace minerals", "Ongoing flowering and fruiting", 6),
            
            # Summer Squash
            (summer_squash, "Transplant & Establishment", 'DAYS', 24, 26, None, None, "from transplant", "P, Mn, Zn, Cu, Co, Fe", "3-5 days after transplanting; High-efficiency chlorophyll reduces the infrared signal that attracts early beetles", 1),
            (summer_squash, "Bud Initiation", 'DAYS', 35, 42, None, None, "from seeding", "**Zn, Mn, B, P**, Ammonium", "Week 2-3 in field; Male and female flower buds form", 2),
            (summer_squash, "Bloom & Pollination", 'DAYS', 42, 49, None, None, "from seeding", "**Ca, Zn, Mn, B**", "Pollination window opens", 3),
            (summer_squash, "Cell Division", 'DAYS', 42, 56, None, None, "from seeding", "**Ca (critical)**, B, Mn", "Rapid cell division, most plants 2 wks", 4),
            (summer_squash, "Fruit Fill", 'DAYS', 7, 14, None, None, "from seeding", "Ca, K, P, Mg", "Fruit expansion to harvest size", 5),
            (summer_squash, "Continuous Cell Division & Fruit Fill", 'DAYS', 50, 100, None, None, "from first flower", "Maintain Ca, K, Mg, B", "Daily to every-other-day harvest", 6),
            
            # Winter Squash
            (winter_squash, "Transplant & Establishment", 'DAYS', 21, 28, None, None, "from seeding", "P, Mn, Zn, Cu, Co, Fe", "Root recovery, establishment", 1),
            (winter_squash, "Bud Initiation", 'DAYS', 35, 42, None, None, "from seeding", "**Zn, Mn, B, P**, Ammonium", "Male/female flower differentiation", 2),
            (summer_squash, "Bloom & Pollination", 'DAYS', 42, 49, None, None, "from seeding", "**Ca, Zn, Mn, B**", "Pollination window opens", 3),
            (winter_squash, "Cell Division", 'DAYS', 42, 56, None, None, "from seeding", "**Ca, Zn, Mn, B**", "Critical pollination window", 4),
            (winter_squash, "Fruit Fill", 'DAYS', 7, 14, None, None, "from seeding", "Ca, K, P, Mg", "Fruit expansion to harvest size", 5),
            (winter_squash, "Continuous Cell Division & Fruit Fill", 'DAYS', 50, 100, None, None, "from first flower", "Maintain Ca, K, Mg, B", "Daily to every-other-day harvest", 6),
            
            # Melon
            (melon, "Transplant & Establishment", 'DAYS', 21, 28, None, None, "from seeding", "P, Mn, Zn, Cu, Co, Fe", "Root recovery, establishment", 1),
            (melon, "Bud Initiation", 'DAYS', 35, 42, None, None, "from seeding", "**Zn, Mn, B, P**, Ammonium", "Male/female flower differentiation", 2),
            (melon, "Bloom & Pollination", 'DAYS', 42, 49, None, None, "from seeding", "**Ca, Zn, Mn, B**", "Pollination window opens", 3),
            (melon, "Cell Division", 'DAYS', 42, 56, None, None, "from seeding", "**Ca, Zn, Mn, B**", "Critical pollination window", 4),
            (melon, "Fruit Fill", 'DAYS', 7, 14, None, None, "from seeding", "Ca, K, P, Mg", "Fruit expansion to harvest size", 5),
            (melon, "Continuous Cell Division & Fruit Fill", 'DAYS', 50, 100, None, None, "from first flower", "Maintain Ca, K, Mg, B", "Daily to every-other-day harvest", 6),
            
            # Sweet Corn
            (sweet_corn, "Germination & Early Seedling", 'DAYS', 0, 10, None, None, "from seeding", "P, Mn, Zn, Cu, Fe", "Seed emergence", 1),
            (sweet_corn, "Transplant & Establishment", 'DAYS', 21, 28, None, None, "from seeding", "P, Mn, Zn, Cu, Co, Fe", "Root recovery, establishment", 2),
            (sweet_corn, "Bud Initiation", 'DAYS', 35, 42, None, None, "from seeding", "**Zn, Mn, B, P**, Ammonium", "Male/female flower differentiation", 3),
            (sweet_corn, "Bloom & Pollination", 'DAYS', 42, 49, None, None, "from seeding", "**Ca, Zn, Mn, B**", "Pollination window opens", 4),
            (sweet_corn, "Cell Division", 'DAYS', 42, 56, None, None, "from seeding", "**Ca, Zn, Mn, B**", "Critical pollination window", 5),
            (sweet_corn, "Fruit Fill", 'DAYS', 7, 14, None, None, "from seeding", "Ca, K, P, Mg", "Fruit expansion to harvest size", 6),
            (sweet_corn, "Ripening", 'DAYS', 50, 100, None, None, "from first flower", "Maintain Ca, K, Mg, B", "Daily to every-other-day harvest", 7),
            
            # Lettuce
            (lettuce, "Germination & Early Seedling", 'DAYS', 0, 7, None, None, "from seeding", "P, Mn, Zn, Cu, Fe", "Seed emergence", 1),
            (lettuce, "Cotyledon to True Leaf", 'DAYS', 7, 14, None, None, "from seeding", "N, Mg, Fe, Mn, P", "Seedling development", 2),
            (lettuce, "Rosette/Head Formation", 'DAYS', 14, 35, None, None, "from seeding/transplant", "N, Mg, Fe, Mn, Ca, P", "Leaf expansion (leaf lettuce) or head formation (head lettuce)", 3),
            (lettuce, "Head Filling (head lettuce)", 'DAYS', 35, 56, None, None, "from seeding/transplant", "N, Ca, Mg, K, adequate photosynthesis", "Dense head development", 4),
            (lettuce, "Harvest Maturity", 'DAYS', 45, 70, None, None, "from seeding/transplant", "Maintain quality", "Harvest before bolting", 5),
            (lettuce, "Bolting (undesirable)", 'DAYS', None, None, None, None, "triggered by heat/long days", "Prevent with cool temps, adequate water", "Flower stalk formation - bitter leaves", 6),
            
            # Brassicas
            (brassicas, "Transplant & Establishment", 'DAYS', 21, 28, None, None, "from seeding", "P, Mn, Zn, Cu, Co, Fe", "Root recovery, establishment", 1),
            (brassicas, "Bud Initiation", 'DAYS', 35, 42, None, None, "from seeding", "**Zn, Mn, B, P**, Ammonium", "Male/female flower differentiation", 2),
            (brassicas, "Bloom & Pollination", 'DAYS', 42, 49, None, None, "from seeding", "**Ca, Zn, Mn, B**", "Pollination window opens", 3),
            (brassicas, "Cell Division", 'DAYS', 42, 56, None, None, "from seeding", "**Ca, Zn, Mn, B**", "Critical pollination window", 4),
            (brassicas, "Fruit Fill", 'DAYS', 7, 14, None, None, "from seeding", "Ca, K, P, Mg", "Fruit expansion to harvest size", 5),
            (brassicas, "Ripening", 'DAYS', 50, 100, None, None, "from first flower", "Maintain Ca, K, Mg, B", "Daily to every-other-day harvest", 6),
            
            # Carrot
            (carrot, "Germination & Early Seedling", 'DAYS', 0, 14, None, None, "from seeding", "P, Mn, Zn, Cu, Fe", "Slow germination", 1),
            (carrot, "Seedling Establishment", 'DAYS', 14, 28, None, None, "from seeding", "N, Mg, Fe, Mn, P", "Top growth develops", 2),
            (carrot, "Early Root Development", 'DAYS', 28, 49, None, None, "from seeding", "P, K, Ca, B", "Taproot begins to swell", 3),
            (carrot, "Root Bulking", 'DAYS', 49, 70, None, None, "from seeding", "K, P, B, Ca, Mg", "Primary root expansion", 4),
            (carrot, "Root Maturation", 'DAYS', 70, 90, None, None, "from seeding", "K, B, adequate photosynthesis from tops", "Sugar accumulation, size increase", 5),
            (carrot, "Ripening", 'DAYS', 70, 120, None, None, "from seeding", "Varies by variety", "Baby to full size harvest", 6),
            
            # Onion
            (onion, "Germination/Transplant", 'DAYS', 0, 14, None, None, "from seeding or sets", "P, Mn, Zn, Cu, Fe", "Establishment", 1),
            (onion, "Vegetative (Leaf) Growth", 'DAYS', 14, 70, None, None, "from planting", "N, Mg, Fe, Mn, P, S", "Leaf number determines bulb size potential", 2),
            (onion, "Bulb Initiation", 'DAYS', 70, 84, None, None, "from planting", "**Triggered by day length** (photoperiod), adequate S", "Long-day vs short-day varieties", 3),
            (onion, "Bulb Swelling", 'DAYS', 84, 120, None, None, "from planting", "K, P, S, Ca, adequate photosynthesis", "Bulb size expansion", 4),
            (onion, "Bulb Maturation", 'DAYS', 120, 140, None, None, "from planting", "K, S, reduce watering", "Neck softening, tops fall over", 5),
            (onion, "Ripening", 'DAYS', 0, 21, None, None, "after harvest", "N/A", "Dry bulbs for storage - not a plant stage", 6),
            
            # Potato
            (potato, "Sprout Emergence", 'DAYS', 0, 21, None, None, "from planting seed tuber", "P, Mn, Zn, Cu, Fe (from seed tuber reserves)", "Sprout breaks soil surface", 1),
            (potato, "Vegetative Growth", 'DAYS', 21, 42, None, None, "from emergence", "N, Mg, Fe, Mn, P", "Vine/foliage development", 2),
            (potato, "Tuber Initiation", 'DAYS', 42, 56, None, None, "from emergence", "**Triggered by photoperiod/temperature**, P, K, Ca", "Underground tubers begin to form on stolons", 3),
            (potato, "Tuber Bulking", 'DAYS', 56, 90, None, None, "from emergence", "K, P, Mg, Ca, adequate photosynthesis from tops", "Majority of tuber size gain", 4),
            (potato, "Tuber Maturation", 'DAYS', 90, 120, None, None, "from emergence", "K, reduce N and water", "Skin set, tops begin to die", 5),
            (potato, "Ripening", 'DAYS', 90, 140, None, None, "from emergence", "Varies: new potatoes (early) or mature storage (late)", "New potatoes tender skin, mature potatoes thicker skin", 6),
            
            # Sunflower
            (sunflower, "Plant & Establishment", 'DAYS', 21, 28, None, None, "from seeding", "P, Mn, Zn, Cu, Co, Fe", "Root recovery, establishment", 1),
            (sunflower, "Bud Initiation", 'DAYS', 35, 42, None, None, "from seeding", "**Zn, Mn, B, P**, Ammonium", "Male/female flower differentiation", 2),
            (sunflower, "Bloom & Pollination", 'DAYS', 42, 49, None, None, "from seeding", "**Ca, Zn, Mn, B**", "Pollination window opens", 3),
            (sunflower, "Cell Division", 'DAYS', 42, 56, None, None, "from seeding", "**Ca, Zn, Mn, B**", "Critical pollination window", 4),
            (sunflower, "Fruit Fill", 'DAYS', 7, 14, None, None, "from seeding", "Ca, K, P, Mg", "Fruit expansion to harvest size", 5),
            (sunflower, "Ripening", 'DAYS', 50, 100, None, None, "from first flower", "Maintain Ca, K, Mg, B", "Daily to every-other-day harvest", 6),
        ]
        
        # Create CPOIs
        for plant_type, name, timing_type, days_low, days_high, month_start, month_end, timing_ref, minerals, purpose, order in cpoi_data:
            CriticalPointInfluence.objects.create(
                plant_type=plant_type,
                name=name,
                timing_type=timing_type,
                timing_days_low=days_low,
                timing_days_high=days_high,
                timing_month_start=month_start,
                timing_month_end=month_end,
                timing_reference=timing_ref,
                critical_minerals=minerals,
                purpose=purpose,
                order=order,
                group=user_group
            )
            created_count += 1
        
        return (created_count, 0, None)
        
    except Exception as e:
        return (0, 0, str(e))


def import_perennial_cpoi_data(user):
    """
    Import perennial CPOI data from the critial_points_of_influence_perennials.txt file.
    Args:
        user: The user performing the import (used to get their group)
    Returns tuple of (created_count, updated_count, error_message).
    """
    try:
        # Get the user's group
        user_group = user.groups.first() if user.groups.exists() else None
        
        # Get or create Perennial categories
        fruit_tree_category, _ = PlantCategory.objects.get_or_create(
            name="Perennial Fruit Trees",
            group=user_group,
            defaults={'description': "Long-lived fruit trees with multi-year growth cycles"}
        )
        
        berry_category, _ = PlantCategory.objects.get_or_create(
            name="Perennial Berry Crops",
            group=user_group,
            defaults={'description': "Perennial berry crops including brambles and vine fruits"}
        )
        
        perennial_veg_category, _ = PlantCategory.objects.get_or_create(
            name="Perennial Vegetables",
            group=user_group,
            defaults={'description': "Long-lived vegetable crops grown for vegetative parts"}
        )
        
        # Delete existing perennial plant types and CPOIs to allow reimport (filtered by user's group)
        PlantType.objects.filter(category__in=[fruit_tree_category, berry_category, perennial_veg_category], group=user_group).delete()
        
        created_count = 0
        
        # Create perennial plant types
        apple = PlantType.objects.create(
            name="Apple Tree",
            category=fruit_tree_category,
            is_annual=False,
            description="Perennial fruit tree - flower buds formed previous season in July-August",
            group=user_group
        )
        created_count += 1
        
        aronia = PlantType.objects.create(
            name="Aronia Berry (Chokeberry)",
            category=berry_category,
            is_annual=False,
            description="Perennial berry bush - flower buds formed previous season",
            group=user_group
        )
        created_count += 1
                
        raspberry_floricane = PlantType.objects.create(
            name="Raspberry (Floricane/Summer-Bearing)",
            category=berry_category,
            is_annual=False,
            description="Perennial - 2-year cycle, fruits on second year canes",
            group=user_group
        )
        created_count += 1
        
        raspberry_primocane = PlantType.objects.create(
            name="Raspberry (Primocane/Fall-Bearing)",
            category=berry_category,
            is_annual=False,
            description="Perennial - fruits on current season canes",
            group=user_group
        )
        created_count += 1
        
        rhubarb = PlantType.objects.create(
            name="Rhubarb",
            category=perennial_veg_category,
            is_annual=False,
            description="Perennial vegetable grown for edible petioles (stalks)",
            group=user_group
        )
        created_count += 1
        
        asparagus = PlantType.objects.create(
            name="Asparagus",
            category=perennial_veg_category,
            is_annual=False,
            description="Perennial vegetable with massive crown/root energy storage, 5-6 ft diameter crown",
            group=user_group
        )
        created_count += 1
        
        # Perennial CPOI data with calendar-based timing
        cpoi_data = [
            # Apple Tree CPOIs - Calendar-based timing
            (apple, "Bud Swell", 'CALENDAR', None, None, None, None, "late winter", "Stored reserves from previous season", "Flower buds were initiated in July-August of previous year", 1),
            (apple, "Silver Tip / Green Tip", 'CALENDAR', None, None, 4, 4, "early April (zone dependent)", "P, Mn, Zn, Cu, Co, Fe", "First sign of spring growth, bud break begins", 2),
            (apple, "Half-Inch Green to Tight Cluster", 'CALENDAR', None, None, 4, 4, "mid-April", "**Zn, Mn, B, P**, Ammonium, Co", "Transition to reproductive dominance, flower cluster development", 3),
            (apple, "Pink Stage", 'CALENDAR', None, None, 4, 4, "late April", "**Zn, Mn, B, Ca**, trace minerals 80-100x higher than leaf tissue", "Critical pre-pollination mineral loading in flower buds", 4),
            (apple, "Bloom/Pollination (King Bloom to Full Bloom)", 'CALENDAR', 7, 10, 4, 5, "late April - early May (5-7 days)", "**Ca (critical), Zn, Mn, B**, all trace minerals", "**MOST CRITICAL WINDOW**: Hormonal shift during pollination - determines fruit set success", 5),
            (apple, "Petal Fall", 'DAYS', 7, 10, None, None, "days after bloom", "**Ca (peak critical)**, B, Mn", "Cell division in fruit embryo begins - prevents June drop", 6),
            (apple, "Cell Division (Fruitlet Development)", 'DAYS', 14, 21, None, None, "days after petal fall", "**Ca (continued critical)**, B, Mn, P", "Cell division determines final fruit size potential - prevents bitter pit", 7),
            (apple, "Fruit Fill & Sizing", 'CALENDAR', None, None, 5, 8, "May - August", "K, P, Mg, S", "Fruit expansion, sugar accumulation", 9),
            (apple, "Color Development & Maturity", 'CALENDAR', None, None, None, None, "late summer (variety dependent)", "**B, K**, trace minerals for ABA production", "Boron for sugar transport, adequate trace minerals for red color (ABA hormone)", 10),
            (apple, "Bud Initiation (for Next Year)", 'CALENDAR', None, None, 8, 10, "late summer - fall", "N, P, K, Mg", "Energy and nutrient storage for winter, next year's bud formation", 11),
            
            # Aronia Berry CPOIs
            (aronia, "Bloom / Pollination", 'CALENDAR', None, None, 3, 3, "early spring", "Stored reserves", "Flower buds formed previous season", 1),            
            (aronia, "Cell Division", 'DAYS', 10, 14, None, None, "days after bloom", "**Ca (peak)**, B, Mn", "Cell division in berry embryos", 2),
            (aronia, "Fruit Fill", 'CALENDAR', None, None, 6, 7, "June - July", "**Ca**, B, K, P", "Cell division to cell expansion transition", 3),
            (aronia, "Ripening", 'CALENDAR', None, None, 8, 9, "August - September", "K, P, Mg, B", "Anthocyanin development, sugar accumulation", 4),
            (aronia, "Bud Initiation (for Following Year)", 'CALENDAR', None, None, 8, 10, "late summer - fall", "Zn, Mn, B, P, N", "Next year's flower buds form in late summer", 5),
            
            # Raspberry Floricane CPOIs
            (raspberry_floricane, "Primocane - Vegetative Growth", 'CALENDAR', None, None, 3, 10, "spring - fall year 1", "Mg, Fe, Mn, N, P, K, Ca", "Vegetative canes grow, no fruit first year", 1),
            (raspberry_floricane, "Floricane - Lateral Shoot & Flower Development", 'CALENDAR', None, None, 4, 5, "April - May", "**Zn, Mn, B, P**, Ammonium, Ca", "Lateral branches form with flower clusters", 2),
            (raspberry_floricane, "Floricane - Bloom / Pollination", 'CALENDAR', None, None, 5, 6, "late May - June", "**Ca (critical), Zn, Mn, B**", "5-7 day window per flower cluster", 3),
            (raspberry_floricane, "Floricane - Fruit Fill", 'CALENDAR', None, None, None, None, "bloom period", "**Ca (peak critical)**, B, Mn", "Determines drupelet formation (aggregate fruit)", 4),
            (raspberry_floricane, "Floricane - Continuous Bloom/Cell Division/Fruit Fill", 'CALENDAR', None, None, 7, 7, "July", "-", "Fruit ripens on 2nd year canes", 5),
            (raspberry_floricane, "Primocane - Bud Initiation in Fall", 'CALENDAR', None, None, 8, 8, "**late summer year 1**", "**Zn, Mn, B, P**, adequate photosynthesis", "Flower buds form for next year's crop", 6),
            
            # Raspberry Primocane CPOIs
            (raspberry_primocane, "Vegetative Growth", 'CALENDAR', None, None, 5, 7, "May - July", "Mg, Fe, Mn, N, P, Ca", "Cane height and leaf development", 2),
            (raspberry_primocane, "Bud Initiation", 'CALENDAR', None, None, 7, 8, "mid-July - August", "**Zn, Mn, B, P**, Ammonium", "Buds form on current year canes", 3),
            (raspberry_primocane, "Bloom / Pollination", 'CALENDAR', None, None, 8, 9, "August - September", "**Ca, Zn, Mn, B**", "Same-season flowering", 4),
            (raspberry_primocane, "Cell Division", 'CALENDAR', None, None, 8, 9, "August - September", "**Ca, Zn, Mn, B**", "Same-season flowering", 5),
            (raspberry_primocane, "Fruit Fill", 'CALENDAR', None, None, 8, 10, "late August - October", "**Ca (critical)**, B, Mn, K, P", "Fall harvest on new canes", 6),
            (raspberry_primocane, "Continuous Bloom/Cell Division/Fruit Fill", 'CALENDAR', None, None, 9, 10, "September - first frost", "-", "Fruit on cane tips", 7),
            
            # Rhubarb CPOIs
            (rhubarb, "Crown Awakening", 'CALENDAR', None, None, 3, 3, "early spring (soil >40°F)", "Mn, Zn, Cu, Co, Fe, P", "Rapid energy mobilization", 1),
            (rhubarb, "Spear/Petiole Emergence", 'CALENDAR', None, None, 4, 5, "April - May", "**Ca**, B, Mg, K, N", "Cell expansion in stalks (petioles)", 2),
            (rhubarb, "Peak Harvest Period", 'CALENDAR', None, None, 5, 6, "May - June", "Maintain **Ca**, K, P, Mg", "Stalk development - edible petioles", 3),
            (rhubarb, "Post-Harvest Leaf Development", 'CALENDAR', None, None, 6, 9, "June - September", "Mg, Fe, Mn, N, P, **adequate photosynthesis**", "Leaves (toxic) power crown for next year", 4),
            (rhubarb, "Energy Storage", 'CALENDAR', None, None, 8, 10, "late summer - fall", "K, P, N", "Crown bulks up for winter", 5),
            
            # Asparagus CPOIs
            (asparagus, "Crown Awakening", 'CALENDAR', None, None, 3, 3, "early spring (soil >50°F)", "Mn, Zn, Cu, Co, Fe, P", "Energy mobilization from storage roots", 1),
            (asparagus, "Spear Emergence", 'CALENDAR', None, None, 4, 5, "late April - May (6-8 weeks)", "**Ca**, B, Mg, K, N, P", "Rapid cell expansion - spears can grow 2\" per day", 2),
            (asparagus, "Harvest Period", 'CALENDAR', None, None, 5, 6, "May - June (until June 30)", "Maintain Ca, B, Mg", "Harvesting depletes crown energy", 3),
            (asparagus, "End Harvest / Fern Development Begins", 'CALENDAR', None, None, 6, 6, "late June", "**N, Mg, Fe, Mn, P** (photosynthesis nutrients)", "**CRITICAL TRANSITION** - remaining spears must fern out", 4),
            (asparagus, "Fern Growth & Photosynthesis", 'CALENDAR', None, None, 7, 10, "July - October", "Mg, Fe, Mn, N, P, K, adequate photosynthesis", "**MOST CRITICAL PERIOD** - ferns can reach 4-6 feet, produce food for next year", 5),
            (asparagus, "Fern Senescence", 'CALENDAR', None, None, 10, 10, "fall", "-", "Ferns must remain until completely dead/frost killed", 6),
        ]
        
        # Create CPOIs
        for plant_type, name, timing_type, days_low, days_high, month_start, month_end, timing_ref, minerals, purpose, order in cpoi_data:
            CriticalPointInfluence.objects.create(
                plant_type=plant_type,
                name=name,
                timing_type=timing_type,
                timing_days_low=days_low,
                timing_days_high=days_high,
                timing_month_start=month_start,
                timing_month_end=month_end,
                timing_reference=timing_ref,
                critical_minerals=minerals,
                purpose=purpose,
                order=order,
                group=user_group
            )
            created_count += 1
        
        return (created_count, 0, None)
        
    except Exception as e:
        return (0, 0, str(e))
