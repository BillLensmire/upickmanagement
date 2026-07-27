from django.apps import AppConfig

# note, this data is imported into the db during makemigrations

def seed_predefined_growth_stages(sender, **kwargs):
    from .models import IndustryPlantProfile, IndustryGrowthStage, PredefinedAmendmentClass

    amendment_types = [
        {
            'name': 'Compost',
            'effective_days': 7
        },
        {
            'name': 'Manure',
            'effective_days': 7
        },
        {
            'name': 'Worm Castings',
            'effective_days': 7
        },
        {
            'name': 'Green Manure/Cover Crop',
            'effective_days': 7
        },
        {
            'name': 'Biochar',
            'effective_days': 7
        },
        {
            'name': 'Peat Moss',
            'effective_days': 7
        },
        {
            'name': 'Coco Coir',
            'effective_days': 7
        },
        {
            'name': 'Humic/Fulvic Acids',
            'effective_days': 7
        },
        {
            'name': 'Soil Conditioner/Surfactant',
            'effective_days': 7
        },
        {
            'name': 'pH Up (Lime)',
            'effective_days': 7
        },
        {
            'name': 'pH Down (Sulfur)',
            'effective_days': 7
        },
        {
            'name': 'Gypsum',
            'effective_days': 45
        },
        {
            'name': 'Calcium',
            'effective_days': 7
        },
        {
            'name': 'Magnesium',
            'effective_days': 7
        },
        {
            'name': 'Sulfur',
            'effective_days': 7
        },
        {
            'name': 'Nitrogen',
            'effective_days': 7
        },
        {
            'name': 'Phosphorus',
            'effective_days': 7
        },
        {
            'name': 'Potassium',
            'effective_days': 7
        },
        {
            'name': 'N-P-K Blend',
            'effective_days': 7
        },
        {
            'name': 'Micronutrients (General)',
            'effective_days': 7
        },
        {
            'name': 'Boron',
            'effective_days': 7
        },
        {
            'name': 'Iron',
            'effective_days': 7
        },
        {
            'name': 'Manganese',
            'effective_days': 7
        },
        {
            'name': 'Zinc',
            'effective_days': 7
        },
        {
            'name': 'Copper',
            'effective_days': 7
        },
        {
            'name': 'Molybdenum',
            'effective_days': 7
        },
        {
            'name': 'Silicon',
            'effective_days': 7
        },
        {
            'name': 'Rock Minerals/Dust',
            'effective_days': 7
        },
        {
            'name': 'Rock Phosphate',
            'effective_days': 7
        },
        {
            'name': 'Greensand',
            'effective_days': 7
        },
        {
            'name': 'Kelp/Seaweed',
            'effective_days': 7
        },
        {
            'name': 'Fish Emulsion/Hydrolysate',
            'effective_days': 7
        },
        {
            'name': 'Blood Meal',
            'effective_days': 7
        },
        {
            'name': 'Bone Meal',
            'effective_days': 7
        },
        {
            'name': 'Feather Meal',
            'effective_days': 7
        },
        {
            'name': 'Alfalfa Meal',
            'effective_days': 7
        },
        {
            'name': 'Inoculant/Mycorrhizae',
            'effective_days': 7
        },
        {
            'name': 'Rhizobia Inoculant',
            'effective_days': 7
        },
        {
            'name': 'Lime',
            'effective_days': 7
        },
        {
            'name': 'Seed Priming',
            'effective_days': 7
        },
        {
            'name': 'Other',
            'effective_days': 7
        },
    ]

    profiles = [
        {
            'plant_kind': 'GENERIC',
            'name': 'Generic',
            'stages': [
                {'code': 'PLANT', 'name': 'Planting', 'order': 10},
                {'code': 'TRANS', 'name': 'Transplanting', 'order': 20},
                {'code': 'GERM', 'name': 'Germination', 'order': 30},
                {'code': 'SEED', 'name': 'Seedling Stage', 'order': 40},
                {'code': 'VEG', 'name': 'Vegetative Stage', 'order': 50},
                {'code': 'FLOW', 'name': 'Flowering Stage', 'order': 60},
                {'code': 'FRUIT', 'name': 'Fruiting Stage', 'order': 70},
                {'code': 'HARV', 'name': 'Harvest', 'order': 80},
                {'code': 'POST', 'name': 'Post-Harvest', 'order': 90},
            ],
        },
        {
            'plant_kind': 'ANNUAL',
            'name': 'Corn',
            'stages': [
                {'code': 'VE', 'name': 'Emergence', 'order': 10},
                {'code': 'V1', 'name': '1 leaf', 'order': 20},
                {'code': 'V2', 'name': '2 leaf', 'order': 30},
                {'code': 'V3', 'name': '3 leaf', 'order': 40},
                {'code': 'V4', 'name': '4 leaf', 'order': 50},
                {'code': 'V5', 'name': '5 leaf', 'order': 60},
                {'code': 'V6', 'name': '6 leaf', 'order': 70},
                {'code': 'VT', 'name': 'Tassel', 'order': 140},
                {'code': 'R1', 'name': 'Silk', 'order': 200},
                {'code': 'R2', 'name': 'Blister', 'order': 210},
                {'code': 'R3', 'name': 'Milk', 'order': 220},
                {'code': 'R4', 'name': 'Dough', 'order': 230},
                {'code': 'R5', 'name': 'Dent', 'order': 240},
                {'code': 'R6', 'name': 'Maturity', 'order': 250},
                {'code': 'POST', 'name': 'Post-Harvest', 'order': 260},
            ],
        },
        {
            'plant_kind': 'ANNUAL',
            'name': 'Soybean',
            'stages': [
                {'code': 'VE', 'name': 'Emergence', 'order': 10},
                {'code': 'VC', 'name': 'Cotyledon', 'order': 20},
                {'code': 'V1', 'name': '1st trifoliate', 'order': 30},
                {'code': 'V2', 'name': '2nd trifoliate', 'order': 40},
                {'code': 'R1', 'name': 'Begin bloom', 'order': 200},
                {'code': 'R2', 'name': 'Full bloom', 'order': 210},
                {'code': 'R3', 'name': 'Begin pod', 'order': 220},
                {'code': 'R4', 'name': 'Full pod', 'order': 230},
                {'code': 'R5', 'name': 'Begin seed', 'order': 240},
                {'code': 'R6', 'name': 'Full seed', 'order': 250},
                {'code': 'R7', 'name': 'Begin maturity', 'order': 260},
                {'code': 'R8', 'name': 'Full maturity', 'order': 270},
                {'code': 'POST', 'name': 'Post-Harvest', 'order': 280},
            ],
        },
        {
            'plant_kind': 'ANNUAL',
            'name': 'Wheat/Barley',
            'stages': [
                {'code': 'Feekes 1', 'name': 'Emergence', 'order': 10},
                {'code': 'Feekes 2', 'name': 'Tillering begins', 'order': 20},
                {'code': 'Feekes 6', 'name': 'First node visible', 'order': 60},
                {'code': 'Feekes 8', 'name': 'Flag leaf visible', 'order': 80},
                {'code': 'Feekes 10', 'name': 'Boot', 'order': 100},
                {'code': 'Feekes 10.5', 'name': 'Flowering', 'order': 120},
                {'code': 'Feekes 11', 'name': 'Ripening', 'order': 130},
                {'code': 'POST', 'name': 'Post-Harvest', 'order': 140},
            ],
        },
        {
            'plant_kind': 'PERENNIAL',
            'name': 'Apple Tree',
            'stages': [
                {'code': 'DORM', 'name': 'Dormant', 'order': 10},
                {'code': 'BB', 'name': 'Bud Break', 'order': 20},
                {'code': 'BLOOM', 'name': 'Bloom', 'order': 30},
                {'code': 'FS', 'name': 'Fruit Set', 'order': 40},
                {'code': 'DEV', 'name': 'Fruit Development', 'order': 50},
                {'code': 'HARV', 'name': 'Harvest', 'order': 60},
                {'code': 'POST', 'name': 'Post-Harvest', 'order': 70},
            ],
        },

        # Raspberries
        {
            'plant_kind': 'PERENNIAL',
            'name': 'Raspberry - Floricane',
            'stages': [
                {'code': 'DORM', 'name': 'Dormant', 'order': 10},
                {'code': 'BUD', 'name': 'Bud Swell / Break', 'order': 20},
                {'code': 'SHOOT', 'name': 'Shoot Growth', 'order': 30},
                {'code': 'BLOOM', 'name': 'Bloom', 'order': 40},
                {'code': 'FS', 'name': 'Fruit Set', 'order': 50},
                {'code': 'FILL', 'name': 'Fruit Fill', 'order': 60},
                {'code': 'HARV', 'name': 'Harvest', 'order': 70},
                {'code': 'POST', 'name': 'Post-Harvest / Cane Renewal', 'order': 80},
            ],
        },
        {
            'plant_kind': 'PERENNIAL',
            'name': 'Raspberry - Primocane',
            'stages': [
                {'code': 'DORM', 'name': 'Dormant', 'order': 10},
                {'code': 'EMERGE', 'name': 'Primocane Emergence', 'order': 20},
                {'code': 'VEG', 'name': 'Vegetative Growth', 'order': 30},
                {'code': 'BUD', 'name': 'Bud / Inflorescence', 'order': 40},
                {'code': 'BLOOM', 'name': 'Bloom', 'order': 50},
                {'code': 'FS', 'name': 'Fruit Set', 'order': 60},
                {'code': 'FILL', 'name': 'Fruit Fill', 'order': 70},
                {'code': 'HARV', 'name': 'Harvest', 'order': 80},
                {'code': 'POST', 'name': 'Post-Harvest', 'order': 90},
            ],
        },

        # Root crops
        {
            'plant_kind': 'ANNUAL',
            'name': 'Potato',
            'stages': [
                {'code': 'PLANT', 'name': 'Planting (seed pieces)', 'order': 10},
                {'code': 'SPROUT', 'name': 'Sprouting', 'order': 20},
                {'code': 'EMERGE', 'name': 'Emergence', 'order': 30},
                {'code': 'VEG', 'name': 'Vegetative Growth', 'order': 40},
                {'code': 'TUBER', 'name': 'Tuber Initiation', 'order': 50},
                {'code': 'BULK', 'name': 'Tuber Bulking', 'order': 60},
                {'code': 'SEN', 'name': 'Senescence', 'order': 70},
                {'code': 'HARV', 'name': 'Harvest', 'order': 80},
                {'code': 'POST', 'name': 'Post-Harvest', 'order': 90},
            ],
        },
        {
            'plant_kind': 'ANNUAL',
            'name': 'Beet',
            'stages': [
                {'code': 'SOW', 'name': 'Direct Sow', 'order': 10},
                {'code': 'EMERGE', 'name': 'Emergence', 'order': 20},
                {'code': 'THIN', 'name': 'Thinning', 'order': 30},
                {'code': 'LEAF', 'name': 'Leaf Growth', 'order': 40},
                {'code': 'ROOT', 'name': 'Root Bulking', 'order': 50},
                {'code': 'HARV', 'name': 'Harvest', 'order': 60},
                {'code': 'POST', 'name': 'Post-Harvest', 'order': 70},
            ],
        },
        {
            'plant_kind': 'ANNUAL',
            'name': 'Carrot',
            'stages': [
                {'code': 'SOW', 'name': 'Direct Sow', 'order': 10},
                {'code': 'EMERGE', 'name': 'Emergence', 'order': 20},
                {'code': 'TRUE', 'name': 'True Leaf', 'order': 30},
                {'code': 'ROOT', 'name': 'Root Development', 'order': 40},
                {'code': 'BULK', 'name': 'Root Bulking', 'order': 50},
                {'code': 'HARV', 'name': 'Harvest', 'order': 60},
                {'code': 'POST', 'name': 'Post-Harvest', 'order': 70},
            ],
        },

        {
            'plant_kind': 'ANNUAL',
            'name': 'Celeriac',
            'stages': [
                {'code': 'SOW', 'name': 'Seed Sowing', 'order': 10},
                {'code': 'GERM', 'name': 'Germination', 'order': 20},
                {'code': 'SEED', 'name': 'Seedling', 'order': 30},
                {'code': 'TRANS', 'name': 'Transplant', 'order': 40},
                {'code': 'LEAF', 'name': 'Leaf Growth', 'order': 50},
                {'code': 'BULB', 'name': 'Root / Bulb Swelling', 'order': 60},
                {'code': 'HARV', 'name': 'Harvest', 'order': 70},
                {'code': 'POST', 'name': 'Post-Harvest', 'order': 80},
            ],
        },

        # Flowers
        {
            'plant_kind': 'ANNUAL',
            'name': 'Sunflower',
            'stages': [
                {'code': 'SOW', 'name': 'Sow', 'order': 10},
                {'code': 'EMERGE', 'name': 'Emergence', 'order': 20},
                {'code': 'VEG', 'name': 'Vegetative Growth', 'order': 30},
                {'code': 'BUD', 'name': 'Bud Formation', 'order': 40},
                {'code': 'BLOOM', 'name': 'Bloom', 'order': 50},
                {'code': 'SEED', 'name': 'Seed Fill', 'order': 60},
                {'code': 'MAT', 'name': 'Maturity', 'order': 70},
                {'code': 'HARV', 'name': 'Harvest', 'order': 80},
                {'code': 'POST', 'name': 'Post-Harvest', 'order': 90},
            ],
        },
        {
            'plant_kind': 'ANNUAL',
            'name': 'Zinnia',
            'stages': [
                {'code': 'SOW', 'name': 'Sow', 'order': 10},
                {'code': 'EMERGE', 'name': 'Emergence', 'order': 20},
                {'code': 'VEG', 'name': 'Vegetative Growth', 'order': 30},
                {'code': 'BUD', 'name': 'Bud Formation', 'order': 40},
                {'code': 'BLOOM', 'name': 'Bloom', 'order': 50},
                {'code': 'CUT', 'name': 'Cut / Harvest Flowers', 'order': 60},
                {'code': 'POST', 'name': 'Post-Harvest', 'order': 70},
            ],
        },

        # Alliums
        {
            'plant_kind': 'ANNUAL',
            'name': 'Garlic',
            'stages': [
                {'code': 'PLANT', 'name': 'Planting (cloves)', 'order': 10},
                {'code': 'ROOT', 'name': 'Rooting', 'order': 20},
                {'code': 'EMERGE', 'name': 'Emergence', 'order': 30},
                {'code': 'LEAF', 'name': 'Leaf Growth', 'order': 40},
                {'code': 'BULB', 'name': 'Bulb Formation', 'order': 50},
                {'code': 'SCAPE', 'name': 'Scape (hardneck)', 'order': 60},
                {'code': 'MAT', 'name': 'Maturity', 'order': 70},
                {'code': 'HARV', 'name': 'Harvest', 'order': 80},
                {'code': 'CURE', 'name': 'Curing', 'order': 90},
                {'code': 'POST', 'name': 'Post-Harvest', 'order': 100},
            ],
        },
        {
            'plant_kind': 'ANNUAL',
            'name': 'Onion',
            'stages': [
                {'code': 'TRANS', 'name': 'Transplant / Set Planting', 'order': 10},
                {'code': 'EST', 'name': 'Establishment', 'order': 20},
                {'code': 'LEAF', 'name': 'Leaf Growth', 'order': 30},
                {'code': 'BULB', 'name': 'Bulbing', 'order': 40},
                {'code': 'TOP', 'name': 'Tops Falling', 'order': 50},
                {'code': 'HARV', 'name': 'Harvest', 'order': 60},
                {'code': 'POST', 'name': 'Post-Harvest', 'order': 70},
                {'code': 'CURE', 'name': 'Curing', 'order': 80},
            ],
        },

        # Cucurbits
        {
            'plant_kind': 'ANNUAL',
            'name': 'Cucumber',
            'stages': [
                {'code': 'SOW', 'name': 'Sow / Transplant', 'order': 10},
                {'code': 'EMERGE', 'name': 'Emergence / Establishment', 'order': 20},
                {'code': 'RUN', 'name': 'Vine Running', 'order': 30},
                {'code': 'FLOW', 'name': 'Flowering', 'order': 40},
                {'code': 'FRUIT', 'name': 'Fruit Set / Development', 'order': 50},
                {'code': 'HARV', 'name': 'Harvest', 'order': 60},
                {'code': 'POST', 'name': 'Post-Harvest', 'order': 70},
            ],
        },
        {
            'plant_kind': 'ANNUAL',
            'name': 'Summer Squash',
            'stages': [
                {'code': 'SOW', 'name': 'Sow / Transplant', 'order': 10},
                {'code': 'EMERGE', 'name': 'Emergence / Establishment', 'order': 20},
                {'code': 'VEG', 'name': 'Vegetative Growth', 'order': 30},
                {'code': 'FLOW', 'name': 'Flowering', 'order': 40},
                {'code': 'FRUIT', 'name': 'Fruit Development', 'order': 50},
                {'code': 'HARV', 'name': 'Harvest', 'order': 60},
                {'code': 'POST', 'name': 'Post-Harvest', 'order': 70},
            ],
        },

        {
            'plant_kind': 'ANNUAL',
            'name': 'Winter Squash',
            'stages': [
                {'code': 'SOW', 'name': 'Sow / Transplant', 'order': 10},
                {'code': 'EMERGE', 'name': 'Emergence / Establishment', 'order': 20},
                {'code': 'RUN', 'name': 'Vine Running', 'order': 30},
                {'code': 'FLOW', 'name': 'Flowering', 'order': 40},
                {'code': 'FRUIT', 'name': 'Fruit Development', 'order': 50},
                {'code': 'MAT', 'name': 'Maturity', 'order': 60},
                {'code': 'HARV', 'name': 'Harvest', 'order': 70},
                {'code': 'POST', 'name': 'Post-Harvest', 'order': 80},
                {'code': 'CURE', 'name': 'Curing', 'order': 90},
                {'code': 'STORE', 'name': 'Storage', 'order': 100},
            ],
        },

        # Perennial vegetable
        {
            'plant_kind': 'PERENNIAL',
            'name': 'Rhubarb',
            'stages': [
                {'code': 'DORM', 'name': 'Dormant', 'order': 10},
                {'code': 'EMERGE', 'name': 'Emergence', 'order': 20},
                {'code': 'GROW', 'name': 'Leaf / Stalk Growth', 'order': 30},
                {'code': 'HARV', 'name': 'Harvest', 'order': 40},
                {'code': 'POST', 'name': 'Post-Harvest / Recharge', 'order': 50},
            ],
        },

        # Solanaceae
        {
            'plant_kind': 'ANNUAL',
            'name': 'Tomato',
            'stages': [
                {'code': 'SOW', 'name': 'Seed Sowing', 'order': 10},
                {'code': 'GERM', 'name': 'Germination', 'order': 20},
                {'code': 'SEED', 'name': 'Seedling', 'order': 30},
                {'code': 'TRANS', 'name': 'Transplant', 'order': 40},
                {'code': 'VEG', 'name': 'Vegetative Growth', 'order': 50},
                {'code': 'FLOW', 'name': 'Flowering', 'order': 60},
                {'code': 'FS', 'name': 'Fruit Set', 'order': 70},
                {'code': 'FILL', 'name': 'Fruit Fill', 'order': 80},
                {'code': 'RIPE', 'name': 'Ripening', 'order': 90},
                {'code': 'HARV', 'name': 'Harvest', 'order': 100},
                {'code': 'POST', 'name': 'Post-Harvest', 'order': 110},
            ],
        },

        {
            'plant_kind': 'ANNUAL',
            'name': 'Broccoli',
            'stages': [
                {'code': 'SOW', 'name': 'Seed Sowing', 'order': 10},
                {'code': 'GERM', 'name': 'Germination', 'order': 20},
                {'code': 'SEED', 'name': 'Seedling', 'order': 30},
                {'code': 'TRANS', 'name': 'Transplant', 'order': 40},
                {'code': 'VEG', 'name': 'Vegetative Growth', 'order': 50},
                {'code': 'HEAD', 'name': 'Head Formation', 'order': 60},
                {'code': 'HARV', 'name': 'Harvest', 'order': 70},
                {'code': 'POST', 'name': 'Post-Harvest', 'order': 80},
                {'code': 'SIDE', 'name': 'Side Shoots (optional)', 'order': 90},
            ],
        },

        {
            'plant_kind': 'ANNUAL',
            'name': 'Brussel Sprouts',
            'stages': [
                {'code': 'SOW', 'name': 'Seed Sowing', 'order': 10},
                {'code': 'GERM', 'name': 'Germination', 'order': 20},
                {'code': 'SEED', 'name': 'Seedling', 'order': 30},
                {'code': 'TRANS', 'name': 'Transplant', 'order': 40},
                {'code': 'VEG', 'name': 'Vegetative Growth', 'order': 50},
                {'code': 'SPROUT', 'name': 'Sprout Initiation', 'order': 60},
                {'code': 'FILL', 'name': 'Sprout Fill', 'order': 70},
                {'code': 'HARV', 'name': 'Harvest', 'order': 80},
                {'code': 'POST', 'name': 'Post-Harvest', 'order': 90},
            ],
        },

        {
            'plant_kind': 'ANNUAL',
            'name': 'Herbs (General)',
            'stages': [
                {'code': 'SOW', 'name': 'Seed Sowing', 'order': 10},
                {'code': 'GERM', 'name': 'Germination', 'order': 20},
                {'code': 'SEED', 'name': 'Seedling', 'order': 30},
                {'code': 'TRANS', 'name': 'Transplant / Pot Up', 'order': 40},
                {'code': 'VEG', 'name': 'Vegetative Growth', 'order': 50},
                {'code': 'PINCH', 'name': 'Pinch / Prune (optional)', 'order': 60},
                {'code': 'HARV', 'name': 'Harvest / Cuttings', 'order': 70},
                {'code': 'POST', 'name': 'Post-Harvest', 'order': 80},
                {'code': 'FLOW', 'name': 'Flowering (optional)', 'order': 90},
            ],
        },

        {
            'plant_kind': 'PERENNIAL',
            'name': 'Asparagus',
            'stages': [
                {'code': 'DORM', 'name': 'Dormant', 'order': 10},
                {'code': 'EMERGE', 'name': 'Spear Emergence', 'order': 20},
                {'code': 'HARV', 'name': 'Harvest Window', 'order': 30},
                {'code': 'FERN', 'name': 'Fern Growth', 'order': 40},
                {'code': 'STORE', 'name': 'Carbohydrate Storage', 'order': 50},
                {'code': 'SEN', 'name': 'Senescence', 'order': 60},
                {'code': 'POST', 'name': 'Post-Harvest', 'order': 70},
            ],
        },
        {
            'plant_kind': 'ANNUAL',
            'name': 'Bell Pepper',
            'stages': [
                {'code': 'SOW', 'name': 'Seed Sowing', 'order': 10},
                {'code': 'GERM', 'name': 'Germination', 'order': 20},
                {'code': 'SEED', 'name': 'Seedling', 'order': 30},
                {'code': 'TRANS', 'name': 'Transplant', 'order': 40},
                {'code': 'VEG', 'name': 'Vegetative Growth', 'order': 50},
                {'code': 'BUD', 'name': 'Bud Formation', 'order': 60},
                {'code': 'FLOW', 'name': 'Flowering', 'order': 70},
                {'code': 'FS', 'name': 'Fruit Set', 'order': 80},
                {'code': 'FILL', 'name': 'Fruit Fill', 'order': 90},
                {'code': 'HARV', 'name': 'Harvest', 'order': 100},
                {'code': 'POST', 'name': 'Post-Harvest', 'order': 110},
            ],
        },
    ]

    for p in profiles:
        profile, _ = IndustryPlantProfile.objects.get_or_create(
            plant_kind=p['plant_kind'],
            name=p['name'],
            defaults={}
        )

        for stage in p['stages']:
            IndustryGrowthStage.objects.get_or_create(
                plant_profile=profile,
                code=stage['code'],
                defaults={'name': stage['name'], 'order': stage['order']}
            )

    for amendment in amendment_types:
        PredefinedAmendmentClass.objects.get_or_create(
            name=amendment['name'],
            defaults={'effective_days': amendment['effective_days']}
        )


class ScheduleConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.schedule'

    def ready(self):
        from django.db.models.signals import post_migrate
        post_migrate.connect(seed_predefined_growth_stages, sender=self)
