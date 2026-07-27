from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group
from apps.chemistry.models import Material, ChelationRatio
from decimal import Decimal


class Command(BaseCommand):
    help = 'Populate chemistry app with initial materials and chelation ratios'

    def add_arguments(self, parser):
        parser.add_argument(
            '--group',
            type=str,
            help='Group name to assign materials to',
        )

    def handle(self, *args, **options):
        group_name = options.get('group')
        
        if group_name:
            try:
                group = Group.objects.get(name=group_name)
            except Group.DoesNotExist:
                self.stdout.write(self.style.ERROR(f'Group "{group_name}" does not exist'))
                return
        else:
            group = Group.objects.first()
            if not group:
                self.stdout.write(self.style.ERROR('No groups found. Please create a group first.'))
                return
        
        self.stdout.write(f'Populating data for group: {group.name}')
        
        minerals_data = [
            {
                'name': 'Manganese (Mn)',
                'element_symbol': 'Mn',
                'molecular_weight': Decimal('54.9380'),
                'elemental_atomic_weight': Decimal('54.9380'),
                'element_percentage': Decimal('100.00'),
                'description': 'Pure manganese element'
            },
            {
                'name': 'Manganese Sulfate (MnSO4·7H2O)',
                'element_symbol': 'Mn',
                'molecular_weight': Decimal('277.11'),
                'elemental_atomic_weight': Decimal('54.9380'),
                'element_percentage': Decimal('32.50'),
                'description': 'Manganese sulfate heptahydrate - Epsom salt'
            },
            {
                'name': 'Iron (Fe)',
                'element_symbol': 'Fe',
                'molecular_weight': Decimal('55.8450'),
                'elemental_atomic_weight': Decimal('55.8450'),
                'element_percentage': Decimal('100.00'),
                'description': 'Pure iron element'
            },
            {
                'name': 'Ferrous Sulfate (FeSO4·7H2O)',
                'element_symbol': 'Fe',
                'molecular_weight': Decimal('278.01'),
                'elemental_atomic_weight': Decimal('55.8450'),
                'element_percentage': Decimal('20.09'),
                'description': 'Ferrous sulfate heptahydrate - common iron salt'
            },
            {
                'name': 'Copper (Cu)',
                'element_symbol': 'Cu',
                'molecular_weight': Decimal('63.5460'),
                'elemental_atomic_weight': Decimal('63.5460'),
                'element_percentage': Decimal('100.00'),
                'description': 'Pure copper element'
            },
            {
                'name': 'Copper Sulfate (CuSO4·5H2O)',
                'element_symbol': 'Cu',
                'molecular_weight': Decimal('249.69'),
                'elemental_atomic_weight': Decimal('63.5460'),
                'element_percentage': Decimal('25.45'),
                'description': 'Copper sulfate pentahydrate - common copper salt'
            },
            {
                'name': 'Cobalt (Co)',
                'element_symbol': 'Co',
                'molecular_weight': Decimal('58.9332'),
                'elemental_atomic_weight': Decimal('58.9332'),
                'element_percentage': Decimal('100.00'),
                'description': 'Pure cobalt element'
            },
            {
                'name': 'Cobalt Sulfate (CoSO4·7H2O)',
                'element_symbol': 'Co',
                'molecular_weight': Decimal('281.10'),
                'elemental_atomic_weight': Decimal('58.9332'),
                'element_percentage': Decimal('20.97'),
                'description': 'Cobalt sulfate heptahydrate - common cobalt salt'
            },
            {
                'name': 'Calcium (Ca)',
                'element_symbol': 'Ca',
                'molecular_weight': Decimal('40.0780'),
                'elemental_atomic_weight': Decimal('40.0780'),
                'element_percentage': Decimal('100.00'),
                'description': 'Pure calcium element'
            },
            {
                'name': 'Calcium Chloride (CaCl2·2H2O)',
                'element_symbol': 'Ca',
                'molecular_weight': Decimal('147.01'),
                'elemental_atomic_weight': Decimal('40.0780'),
                'element_percentage': Decimal('27.26'),
                'description': 'Calcium chloride dihydrate - common calcium salt'
            },
            {
                'name': 'Magnesium (Mg)',
                'element_symbol': 'Mg',
                'molecular_weight': Decimal('24.3050'),
                'elemental_atomic_weight': Decimal('24.3050'),
                'element_percentage': Decimal('100.00'),
                'description': 'Pure magnesium element'
            },
            {
                'name': 'Magnesium Sulfate (MgSO4·7H2O)',
                'element_symbol': 'Mg',
                'molecular_weight': Decimal('246.47'),
                'elemental_atomic_weight': Decimal('24.3050'),
                'element_percentage': Decimal('9.86'),
                'description': 'Magnesium sulfate heptahydrate (Epsom salt)'
            },
        ]
        
        chelators_data = [
            {
                'name': 'Citric Acid',
                'molecular_weight': Decimal('192.1240'),
                'description': 'Organic acid chelator, commonly used for mineral chelation. Forms stable 1:1 complexes with most divalent metals.'
            },
            {
                'name': 'Glycine',
                'molecular_weight': Decimal('75.0670'),
                'description': 'Amino acid chelator. Forms 2:1 complexes (two glycine molecules per metal ion) with excellent bioavailability.'
            },
            {
                'name': 'Humic Acid',
                'molecular_weight': Decimal('500.0000'),
                'description': 'Natural organic chelator from decomposed plant material. Variable molecular weight, approximate value used.'
            },
            {
                'name': 'EDTA',
                'molecular_weight': Decimal('292.2400'),
                'description': 'Ethylenediaminetetraacetic acid - strong synthetic chelator. Forms very stable 1:1 complexes.'
            },
            {
                'name': 'Fulvic Acid',
                'molecular_weight': Decimal('350.0000'),
                'description': 'Natural organic chelator, smaller than humic acid. Variable molecular weight, approximate value used.'
            },
        ]
        
        created_minerals = 0
        for mineral_data in minerals_data:
            material, created = Material.objects.get_or_create(
                group=group,
                name=mineral_data['name'],
                material_type='mineral',
                defaults={
                    'molecular_weight': mineral_data['molecular_weight'],
                    'element_symbol': mineral_data['element_symbol'],
                    'element_percentage': mineral_data['element_percentage'],
                    'elemental_atomic_weight': mineral_data['elemental_atomic_weight'],
                    'description': mineral_data['description'],
                    'is_active': True
                }
            )
            if created:
                created_minerals += 1
                self.stdout.write(self.style.SUCCESS(f'  Created mineral: {material.name}'))
        
        created_chelators = 0
        for chelator_data in chelators_data:
            material, created = Material.objects.get_or_create(
                group=group,
                name=chelator_data['name'],
                material_type='chelator',
                defaults={
                    'molecular_weight': chelator_data['molecular_weight'],
                    'description': chelator_data['description'],
                    'is_active': True
                }
            )
            if created:
                created_chelators += 1
                self.stdout.write(self.style.SUCCESS(f'  Created chelator: {material.name}'))
        
        ratios_data = [
            ('Manganese (Mn)', 'Citric Acid', Decimal('1.00'), True, '1:1 ratio commonly used for manganese chelation'),
            ('Manganese (Mn)', 'Glycine', Decimal('2.00'), True, '2:1 ratio for glycine-manganese chelate'),
            ('Manganese Sulfate (MnSO4·H2O)', 'Citric Acid', Decimal('1.00'), True, '1:1 ratio for manganese salt'),
            ('Manganese Sulfate (MnSO4·H2O)', 'Glycine', Decimal('2.00'), True, '2:1 ratio for manganese salt'),
            
            ('Iron (Fe)', 'Citric Acid', Decimal('1.00'), True, '1:1 ratio for iron chelation'),
            ('Iron (Fe)', 'Glycine', Decimal('2.00'), True, '2:1 ratio for iron-glycine chelate'),
            ('Ferrous Sulfate (FeSO4·7H2O)', 'Citric Acid', Decimal('1.00'), True, '1:1 ratio for ferrous salt'),
            ('Ferrous Sulfate (FeSO4·7H2O)', 'Glycine', Decimal('2.00'), True, '2:1 ratio for ferrous salt'),
            
            ('Copper (Cu)', 'Citric Acid', Decimal('1.00'), True, '1:1 ratio for copper chelation'),
            ('Copper (Cu)', 'Glycine', Decimal('2.00'), True, '2:1 ratio for copper-glycine chelate'),
            ('Copper Sulfate (CuSO4·5H2O)', 'Citric Acid', Decimal('1.00'), True, '1:1 ratio for copper salt'),
            ('Copper Sulfate (CuSO4·5H2O)', 'Glycine', Decimal('2.00'), True, '2:1 ratio for copper salt'),
            
            ('Cobalt (Co)', 'Citric Acid', Decimal('1.00'), True, '1:1 ratio for cobalt chelation'),
            ('Cobalt (Co)', 'Glycine', Decimal('2.00'), True, '2:1 ratio for cobalt-glycine chelate'),
            
            ('Calcium (Ca)', 'Citric Acid', Decimal('1.00'), True, '1:1 ratio for calcium chelation'),
            ('Calcium (Ca)', 'Glycine', Decimal('2.00'), True, '2:1 ratio for calcium-glycine chelate'),
            
            ('Magnesium (Mg)', 'Citric Acid', Decimal('1.00'), True, '1:1 ratio for magnesium chelation'),
            ('Magnesium (Mg)', 'Glycine', Decimal('2.00'), True, '2:1 ratio for magnesium-glycine chelate'),
            ('Magnesium Sulfate (MgSO4·7H2O)', 'Citric Acid', Decimal('1.00'), True, '1:1 ratio for Epsom salt'),
            ('Magnesium Sulfate (MgSO4·7H2O)', 'Glycine', Decimal('2.00'), True, '2:1 ratio for Epsom salt'),
            
            ('Iron (Fe)', 'Humic Acid', Decimal('1.00'), False, 'Alternative chelator for iron'),
            ('Copper (Cu)', 'EDTA', Decimal('1.00'), False, 'Strong chelation for copper'),
            ('Manganese (Mn)', 'Fulvic Acid', Decimal('1.00'), False, 'Alternative natural chelator'),
        ]
        
        created_ratios = 0
        for mineral_name, chelator_name, molar_ratio, is_recommended, notes in ratios_data:
            try:
                mineral = Material.objects.get(group=group, name=mineral_name, material_type='mineral')
                chelator = Material.objects.get(group=group, name=chelator_name, material_type='chelator')
                
                ratio, created = ChelationRatio.objects.get_or_create(
                    group=group,
                    mineral=mineral,
                    chelator=chelator,
                    defaults={
                        'molar_ratio': molar_ratio,
                        'is_recommended': is_recommended,
                        'notes': notes
                    }
                )
                if created:
                    created_ratios += 1
                    self.stdout.write(self.style.SUCCESS(f'  Created ratio: {mineral.name} + {chelator.name} ({molar_ratio}:1)'))
            except Material.DoesNotExist:
                self.stdout.write(self.style.WARNING(f'  Skipped ratio: {mineral_name} or {chelator_name} not found'))
        
        self.stdout.write(self.style.SUCCESS(f'\nSummary:'))
        self.stdout.write(self.style.SUCCESS(f'  Minerals created: {created_minerals}'))
        self.stdout.write(self.style.SUCCESS(f'  Chelators created: {created_chelators}'))
        self.stdout.write(self.style.SUCCESS(f'  Ratios created: {created_ratios}'))
        self.stdout.write(self.style.SUCCESS(f'\nData population complete for group: {group.name}'))
