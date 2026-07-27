# Seedmgr Database Migration

This document describes the process for migrating seedmgr app data from the development database (`dev.sqlite3`) to the production database (`production.sqlite3`).

## Migration Scripts

Two migration scripts are provided:

### 1. Standalone Script (Recommended)

The `migrate_seedmgr_standalone.py` script is a standalone Python script that uses direct SQLite connections without requiring Django's connection framework. This script is more reliable and doesn't depend on Django's database configuration.

### 2. Django-based Script

The `migrate_seedmgr.py` script uses Django's database connections framework. This script may require additional configuration depending on your Django version and setup.

## What Gets Migrated

Both scripts transfer all seedmgr-related records from the development database to the production database, including:

1. SeedSavingRecord - The main model for tracking seed saving records
2. SeedImage - Images associated with seed saving records
3. ViabilityTest - Germination test records for seeds

The scripts also handle dependencies by:
- Creating or finding matching User records in the production database
- Creating or finding matching Variety records in the production database
- Maintaining relationships between records (e.g., parent-child relationships between seed generations)

## Prerequisites

- Both databases (`dev.sqlite3` and `production.sqlite3`) must be accessible
- For the Django-based script, the Django project must be properly configured
- The scripts must be run from the project root directory

## Running the Migration

### Using the Standalone Script (Recommended)

```bash
cd /home/bill/devai/upickmanagement/upick
python migrate_seedmgr_standalone.py
```

### Using the Django-based Script

```bash
cd /home/bill/devai/upickmanagement/upick
python migrate_seedmgr.py
```

## Migration Process

Both scripts follow these steps:

1. Connect to both the development and production databases
2. Migrate SeedSavingRecord entries first
3. Create a mapping between original record IDs and new record IDs
4. Migrate SeedImage entries, linking them to the migrated SeedSavingRecord entries
5. Migrate ViabilityTest entries, linking them to the migrated SeedSavingRecord entries
6. Update any parent-child relationships between seed records

## Error Handling

The scripts include error handling to:
- Skip records with missing dependencies
- Skip records that already exist in the production database
- Log all actions and errors for review

## Verification

After running the migration, you should verify:
1. The number of records migrated matches the expected count
2. Sample records have all their data and relationships intact
3. The application works correctly with the migrated data

## Backup

Before running these scripts on a production system, it's recommended to create a backup of the production database:

```bash
cp /home/bill/devai/upickmanagement/upick/production.sqlite3 /home/bill/devai/upickmanagement/upick/production.sqlite3.backup
```

## Troubleshooting

If you encounter issues:

1. Check the console output for specific error messages
2. Verify that all required dependencies are available in the production database
3. Ensure the database schema is compatible between development and production
4. Consider running with a smaller subset of data first for testing

### Common Issues

#### Django-based Script
- If you encounter database configuration errors, try using the standalone script instead
- Django version compatibility issues may occur with the Django-based script

#### Standalone Script
- Ensure both database files have the correct permissions
- If schema differences exist between databases, some fields may need manual adjustment
