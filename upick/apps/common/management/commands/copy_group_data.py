"""
Management command to copy all database records from one group to another.
This command identifies all models with a 'group' ForeignKey field and copies
records from the source group to the destination group.
"""

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import Group
from django.apps import apps
from django.db import transaction, IntegrityError
from django.core.files.base import ContentFile
import sys


class Command(BaseCommand):
    help = 'Copy all database records associated with one group to another group'

    def add_arguments(self, parser):
        parser.add_argument(
            '--source',
            type=str,
            help='Name of the source group to copy from',
        )
        parser.add_argument(
            '--destination',
            type=str,
            help='Name of the destination group to copy to',
        )
        parser.add_argument(
            '--list-groups',
            action='store_true',
            help='List all available groups',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be copied without actually copying',
        )

    def handle(self, *args, **options):
        # List groups if requested
        if options['list_groups']:
            self.list_groups()
            return

        # Get source and destination group names
        source_name = options.get('source')
        destination_name = options.get('destination')

        # Interactive mode if not provided
        if not source_name or not destination_name:
            self.stdout.write(self.style.WARNING('Interactive mode'))
            self.list_groups()
            source_name = input('\nEnter source group name: ').strip()
            destination_name = input('Enter destination group name: ').strip()

        # Validate groups
        try:
            source_group = Group.objects.get(name=source_name)
        except Group.DoesNotExist:
            raise CommandError(f'Source group "{source_name}" does not exist')

        try:
            destination_group = Group.objects.get(name=destination_name)
        except Group.DoesNotExist:
            raise CommandError(f'Destination group "{destination_name}" does not exist')

        if source_group == destination_group:
            raise CommandError('Source and destination groups must be different')

        # Find all models with a 'group' field
        models_with_group = self.find_models_with_group_field()

        if not models_with_group:
            self.stdout.write(self.style.WARNING('No models found with group field'))
            return

        # Find related models without group field (like FoliarDrenchRecipeItem)
        related_models = self.find_related_models_without_group(models_with_group)

        # Display what will be copied
        self.stdout.write(self.style.SUCCESS(f'\nCopying from "{source_name}" to "{destination_name}"'))
        self.stdout.write(f'Found {len(models_with_group)} models with group field:\n')

        copy_plan = []
        total_records = 0

        for model in models_with_group:
            count = model.objects.filter(group=source_group).count()
            if count > 0:
                copy_plan.append((model, count, True))  # True = has group field
                total_records += count
                self.stdout.write(f'  - {model._meta.label}: {count} records')
        
        # Add related models to the copy plan
        if related_models:
            self.stdout.write(f'\nFound {len(related_models)} related models without group field:\n')
            for model, parent_model in related_models:
                count = self.count_related_records(model, parent_model, source_group)
                if count > 0:
                    copy_plan.append((model, count, False))  # False = no group field
                    total_records += count
                    self.stdout.write(f'  - {model._meta.label}: {count} records (via {parent_model._meta.label})')

        if total_records == 0:
            self.stdout.write(self.style.WARNING(f'\nNo records found for group "{source_name}"'))
            return

        self.stdout.write(f'\nTotal records to copy: {total_records}')

        # Dry run mode
        if options['dry_run']:
            self.stdout.write(self.style.WARNING('\n[DRY RUN] No changes will be made'))
            return

        # Confirm before proceeding
        if not options.get('source') or not options.get('destination'):
            confirm = input(f'\nProceed with copying {total_records} records? (yes/no): ')
            if confirm.lower() != 'yes':
                self.stdout.write(self.style.WARNING('Operation cancelled'))
                return

        # Perform the copy
        self.copy_records(source_group, destination_group, copy_plan)

    def list_groups(self):
        """List all available groups"""
        groups = Group.objects.all().order_by('name')
        if not groups:
            self.stdout.write(self.style.WARNING('No groups found in the database'))
            return

        self.stdout.write(self.style.SUCCESS('\nAvailable groups:'))
        for group in groups:
            record_count = self.count_group_records(group)
            self.stdout.write(f'  - {group.name} ({record_count} total records)')

    def find_models_with_group_field(self):
        """Find all models that have a 'group' ForeignKey field"""
        models_with_group = []

        for model in apps.get_models():
            # Skip models from certain apps
            if model._meta.app_label in ['auth', 'contenttypes', 'sessions', 'admin']:
                continue

            # Check if model has a 'group' field
            if hasattr(model, 'group'):
                field = model._meta.get_field('group')
                # Verify it's a ForeignKey to Group
                if field.related_model == Group:
                    models_with_group.append(model)

        # Sort by dependency order (models with no foreign keys first)
        return self.sort_models_by_dependency(models_with_group)

    def sort_models_by_dependency(self, models):
        """Sort models by their dependencies to avoid foreign key issues"""
        # Simple topological sort based on foreign key relationships
        sorted_models = []
        remaining_models = list(models)
        max_iterations = len(models) * 2

        iteration = 0
        while remaining_models and iteration < max_iterations:
            iteration += 1
            for model in list(remaining_models):
                # Check if all related models are already processed
                dependencies_met = True
                for field in model._meta.get_fields():
                    if field.many_to_one and field.related_model in remaining_models:
                        if field.related_model != model:  # Skip self-references
                            dependencies_met = False
                            break

                if dependencies_met:
                    sorted_models.append(model)
                    remaining_models.remove(model)

        # Add any remaining models (circular dependencies or self-references)
        sorted_models.extend(remaining_models)

        return sorted_models

    def count_group_records(self, group):
        """Count total records for a group across all models"""
        models_with_group = self.find_models_with_group_field()
        total = 0
        for model in models_with_group:
            total += model.objects.filter(group=group).count()
        return total

    def find_related_models_without_group(self, models_with_group):
        """Find models that don't have a group field but are related to models that do"""
        related_models = []
        
        for model in apps.get_models():
            # Skip models from certain apps
            if model._meta.app_label in ['auth', 'contenttypes', 'sessions', 'admin']:
                continue
            
            # Skip if model already has a group field
            if model in models_with_group:
                continue
            
            # Check if model has a ForeignKey to any model with a group field
            for field in model._meta.get_fields():
                if field.many_to_one and field.related_model in models_with_group:
                    related_models.append((model, field.related_model))
                    break  # Only need one parent relationship
        
        return related_models

    def count_related_records(self, model, parent_model, source_group):
        """Count records in a related model based on parent group"""
        # Find the field that links to the parent model
        parent_field = None
        for field in model._meta.get_fields():
            if field.many_to_one and field.related_model == parent_model:
                parent_field = field.name
                break
        
        if not parent_field:
            return 0
        
        # Count records where parent belongs to source group
        filter_kwargs = {f'{parent_field}__group': source_group}
        return model.objects.filter(**filter_kwargs).count()

    def copy_records(self, source_group, destination_group, copy_plan):
        """Copy records from source group to destination group"""
        self.stdout.write(self.style.SUCCESS('\nStarting copy operation...'))

        # Track old ID to new ID mappings for foreign key updates
        id_mappings = {}

        copied_count = 0
        skipped_count = 0
        error_count = 0
        
        for model, count, has_group_field in copy_plan:
            model_name = model._meta.label
            self.stdout.write(f'\nCopying {model_name}...')

            # Get records based on whether model has group field
            if has_group_field:
                records = list(model.objects.filter(group=source_group))
            else:
                # For models without group field, find via parent relationship
                records = []
                for field in model._meta.get_fields():
                    if field.many_to_one:
                        parent_model = field.related_model
                        # Check if this parent has a group field
                        if hasattr(parent_model, 'group'):
                            filter_kwargs = {f'{field.name}__group': source_group}
                            records = list(model.objects.filter(**filter_kwargs))
                            break

            for record in records:
                old_id = record.pk
                old_record = record

                # Create a copy of the record
                record.pk = None
                record.id = None
                
                # Set group field if model has one
                if has_group_field:
                    record.group = destination_group

                # Handle foreign key relationships to other copied records
                for field in model._meta.get_fields():
                    if field.many_to_one and field.related_model != Group:
                        related_model = field.related_model
                        # Get the old related ID
                        old_related_id = getattr(old_record, field.name + '_id', None)
                        if old_related_id:
                            # Check if we have a mapping for this ID
                            mapping_key = f"{related_model._meta.label}_{old_related_id}"
                            if mapping_key in id_mappings:
                                # Update to the new ID
                                setattr(record, field.name + '_id', id_mappings[mapping_key])

                # Handle file and image fields
                for field in model._meta.get_fields():
                    if hasattr(field, 'upload_to'):  # FileField or ImageField
                        file_field = getattr(old_record, field.name)
                        if file_field:
                            try:
                                # Copy the file
                                file_content = file_field.read()
                                new_file = ContentFile(file_content)
                                getattr(record, field.name).save(
                                    file_field.name.split('/')[-1],
                                    new_file,
                                    save=False
                                )
                            except Exception as e:
                                self.stdout.write(
                                    self.style.WARNING(
                                        f'  Warning: Could not copy file for {field.name}: {e}'
                                    )
                                )

                # Save the new record with savepoint for transaction isolation
                try:
                    with transaction.atomic():
                        record.save()
                        copied_count += 1

                        # Store the ID mapping
                        mapping_key = f"{model_name}_{old_id}"
                        id_mappings[mapping_key] = record.pk

                        if copied_count % 10 == 0:
                            self.stdout.write(f'  Copied {copied_count} records...', ending='\r')
                            sys.stdout.flush()

                except IntegrityError as e:
                    skipped_count += 1
                    error_msg = str(e)
                    if 'UNIQUE constraint' in error_msg:
                        self.stdout.write(
                            self.style.WARNING(f'  Skipped record {old_id}: Already exists (unique constraint)')
                        )
                    else:
                        self.stdout.write(
                            self.style.WARNING(f'  Skipped record {old_id}: {error_msg}')
                        )
                        
                except Exception as e:
                    error_count += 1
                    self.stdout.write(
                        self.style.ERROR(f'  Error copying record {old_id}: {e}')
                    )

            self.stdout.write(self.style.SUCCESS(f'  ✓ Completed {model_name}'))

        self.stdout.write(self.style.SUCCESS(f'\n\nCopy operation completed!'))
        self.stdout.write(f'Successfully copied: {copied_count} records')
        if skipped_count > 0:
            self.stdout.write(self.style.WARNING(f'Skipped (duplicates): {skipped_count} records'))
        if error_count > 0:
            self.stdout.write(self.style.ERROR(f'Errors: {error_count} records'))
        self.stdout.write(f'\nFrom: {source_group.name}')
        self.stdout.write(f'To: {destination_group.name}')
