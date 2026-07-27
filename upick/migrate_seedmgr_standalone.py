#!/usr/bin/env python
"""
Migration script to transfer seedmgr records from dev.sqlite3 to production.sqlite3
This is a standalone version that uses direct sqlite3 connections instead of Django's connection framework
"""
import os
import sys
import sqlite3
import uuid
from datetime import datetime

# Set up paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEV_DB_PATH = os.path.join(BASE_DIR, 'dev.sqlite3')
PROD_DB_PATH = os.path.join(BASE_DIR, 'production.sqlite3')

def get_connection(db_path):
    """Create a connection to the SQLite database"""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  # This enables column access by name
    return conn

def get_or_create_user(source_user_id, source_conn, dest_conn):
    """
    Get or create a user in the destination database based on source user ID
    """
    # Get user from source database
    cursor = source_conn.cursor()
    cursor.execute("SELECT username, email, first_name, last_name, is_staff, is_superuser, is_active, date_joined FROM auth_user WHERE id = ?", [source_user_id])
    user_data = cursor.fetchone()
        
    if not user_data:
        print(f"User with ID {source_user_id} not found in source database")
        return None
        
    username, email, first_name, last_name, is_staff, is_superuser, is_active, date_joined = user_data
    
    # Check if user exists in destination database
    cursor = dest_conn.cursor()
    cursor.execute("SELECT id FROM auth_user WHERE username = ?", [username])
    dest_user = cursor.fetchone()
        
    if dest_user:
        return dest_user['id']
    else:
        # Create user in destination database
        cursor = dest_conn.cursor()
        cursor.execute("""
            INSERT INTO auth_user (username, email, first_name, last_name, is_staff, is_superuser, is_active, 
                                  password, date_joined, last_login)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [username, email, first_name, last_name, is_staff, is_superuser, is_active, 
              'pbkdf2_sha256$600000$unusable$', date_joined, datetime.now().isoformat()])
        dest_conn.commit()
        new_user_id = cursor.lastrowid
        print(f"Created user {username} with ID {new_user_id} in destination database")
        return new_user_id

def get_or_create_variety(source_variety_id, source_conn, dest_conn):
    """
    Get or create a variety in the destination database based on source variety ID
    """
    # Get variety from source database
    cursor = source_conn.cursor()
    cursor.execute("""
        SELECT variety_plant_id, group_id, variety_open_pollinated, variety_plan_to_save_seed, 
               variety_name, variety_description, variety_planting_method, variety_spacing_between_plants,
               variety_spacing_between_rows, variety_days_to_maturity, variety_days_from_seed_to_transplant,
               variety_days_from_frost_to_transplant, number_of_harvest_days, variety_planting_season,
               created_at, updated_at
        FROM plants_variety 
        WHERE id = ?
    """, [source_variety_id])
    variety_data = cursor.fetchone()
        
    if not variety_data:
        print(f"Variety with ID {source_variety_id} not found in source database")
        return None
        
    (variety_plant_id, group_id, variety_open_pollinated, variety_plan_to_save_seed, 
     variety_name, variety_description, variety_planting_method, variety_spacing_between_plants,
     variety_spacing_between_rows, variety_days_to_maturity, variety_days_from_seed_to_transplant,
     variety_days_from_frost_to_transplant, number_of_harvest_days, variety_planting_season,
     created_at, updated_at) = variety_data
    
    # Check if variety exists in destination database
    cursor = dest_conn.cursor()
    cursor.execute("SELECT id FROM plants_variety WHERE variety_name = ?", [variety_name])
    dest_variety = cursor.fetchone()
        
    if dest_variety:
        return dest_variety['id']
    else:
        # Get or create plant in destination database if needed
        plant_id = None
        if variety_plant_id:
            cursor = source_conn.cursor()
            cursor.execute("SELECT name FROM plants_plant WHERE id = ?", [variety_plant_id])
            plant_data = cursor.fetchone()
            plant_name = plant_data['name'] if plant_data else None
                
            if plant_name:
                cursor = dest_conn.cursor()
                cursor.execute("SELECT id FROM plants_plant WHERE name = ?", [plant_name])
                dest_plant = cursor.fetchone()
                    
                if dest_plant:
                    plant_id = dest_plant['id']
                else:
                    # Create basic plant record
                    cursor = dest_conn.cursor()
                    cursor.execute("""
                        INSERT INTO plants_plant (name, height_inches, created_at, updated_at)
                        VALUES (?, ?, ?, ?)
                    """, [plant_name, 12, datetime.now().isoformat(), datetime.now().isoformat()])
                    dest_conn.commit()
                    plant_id = cursor.lastrowid
                    print(f"Created plant {plant_name} with ID {plant_id} in destination database")
        
        # Create variety in destination database
        cursor = dest_conn.cursor()
        cursor.execute("""
            INSERT INTO plants_variety (
                variety_plant_id, group_id, variety_open_pollinated, variety_plan_to_save_seed, 
                variety_name, variety_description, variety_planting_method, variety_spacing_between_plants,
                variety_spacing_between_rows, variety_days_to_maturity, variety_days_from_seed_to_transplant,
                variety_days_from_frost_to_transplant, number_of_harvest_days, variety_planting_season,
                created_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            plant_id, None, variety_open_pollinated, variety_plan_to_save_seed, 
            variety_name, variety_description, variety_planting_method, variety_spacing_between_plants,
            variety_spacing_between_rows, variety_days_to_maturity, variety_days_from_seed_to_transplant,
            variety_days_from_frost_to_transplant, number_of_harvest_days, variety_planting_season,
            created_at, updated_at
        ])
        dest_conn.commit()
        new_variety_id = cursor.lastrowid
        print(f"Created variety {variety_name} with ID {new_variety_id} in destination database")
        return new_variety_id

def migrate_seed_saving_records(source_conn, dest_conn):
    """
    Migrate SeedSavingRecord data from source to destination database
    """
    print("Starting migration of SeedSavingRecord...")
    
    # Get all SeedSavingRecord from source database
    cursor = source_conn.cursor()
    cursor.execute("""
        SELECT id, created_by_id, created_date, updated_date, variety_id, variety_name_override,
               scientific_name, seed_type, pollination_type, harvest_year, harvest_date,
               harvest_location, seed_source, parent_generation_id, generation_number,
               plant_performance_notes, selection_criteria, fruit_history, processing_method,
               processing_date, storage_method, storage_location, storage_condition,
               estimated_seed_count, weight_grams, last_viability_test_date,
               last_viability_percentage, viability_status, general_notes, isolation_method,
               potential_crosses, qr_code_data, label_printed, label_printed_date
        FROM seedmgr_seedsavingrecord
    """)
    records = cursor.fetchall()
    
    print(f"Found {len(records)} seed saving records to migrate")
    
    # ID mapping to track original IDs to new IDs
    id_mapping = {}
    
    # Migrate each record
    for record in records:
        record_id = record['id']
        
        # Get or create user in destination database
        dest_user_id = get_or_create_user(record['created_by_id'], source_conn, dest_conn)
        if not dest_user_id:
            print(f"Skipping record {record_id} due to missing user")
            continue
        
        # Get or create variety in destination database
        dest_variety_id = get_or_create_variety(record['variety_id'], source_conn, dest_conn)
        if not dest_variety_id:
            print(f"Skipping record {record_id} due to missing variety")
            continue
        
        # Handle parent generation reference
        dest_parent_id = None
        if record['parent_generation_id']:
            dest_parent_id = id_mapping.get(str(record['parent_generation_id']))
            if not dest_parent_id:
                print(f"Warning: Parent generation {record['parent_generation_id']} not yet migrated for record {record_id}")
        
        # Check if record with this ID already exists in destination
        cursor = dest_conn.cursor()
        cursor.execute("SELECT id FROM seedmgr_seedsavingrecord WHERE id = ?", [record_id])
        existing_record = cursor.fetchone()
        
        if existing_record:
            print(f"Record with ID {record_id} already exists in destination database, skipping")
            id_mapping[str(record_id)] = record_id
            continue
        
        # Insert record into destination database
        cursor = dest_conn.cursor()
        cursor.execute("""
            INSERT INTO seedmgr_seedsavingrecord (
                id, created_by_id, created_date, updated_date, variety_id, variety_name_override,
                scientific_name, seed_type, pollination_type, harvest_year, harvest_date,
                harvest_location, seed_source, parent_generation_id, generation_number,
                plant_performance_notes, selection_criteria, fruit_history, processing_method,
                processing_date, storage_method, storage_location, storage_condition,
                estimated_seed_count, weight_grams, last_viability_test_date,
                last_viability_percentage, viability_status, general_notes, isolation_method,
                potential_crosses, qr_code_data, label_printed, label_printed_date
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            record_id, dest_user_id, record['created_date'], record['updated_date'], dest_variety_id, record['variety_name_override'],
            record['scientific_name'], record['seed_type'], record['pollination_type'], record['harvest_year'], record['harvest_date'],
            record['harvest_location'], record['seed_source'], dest_parent_id, record['generation_number'],
            record['plant_performance_notes'], record['selection_criteria'], record['fruit_history'], record['processing_method'],
            record['processing_date'], record['storage_method'], record['storage_location'], record['storage_condition'],
            record['estimated_seed_count'], record['weight_grams'], record['last_viability_test_date'],
            record['last_viability_percentage'], record['viability_status'], record['general_notes'], record['isolation_method'],
            record['potential_crosses'], record['qr_code_data'], record['label_printed'], record['label_printed_date']
        ])
        dest_conn.commit()
        
        # Store ID mapping
        id_mapping[str(record_id)] = record_id
        print(f"Migrated seed saving record {record_id}")
    
    # Update parent generation references now that all records are migrated
    for record in records:
        record_id = record['id']
        parent_generation_id = record['parent_generation_id']
        
        if parent_generation_id and str(parent_generation_id) in id_mapping:
            cursor = dest_conn.cursor()
            cursor.execute("""
                UPDATE seedmgr_seedsavingrecord
                SET parent_generation_id = ?
                WHERE id = ?
            """, [id_mapping[str(parent_generation_id)], record_id])
            dest_conn.commit()
    
    return id_mapping

def migrate_seed_images(id_mapping, source_conn, dest_conn):
    """
    Migrate SeedImage data from source to destination database
    """
    print("Starting migration of SeedImage...")
    
    # Get all SeedImage from source database
    cursor = source_conn.cursor()
    cursor.execute("""
        SELECT id, seed_record_id, image, image_type, caption, taken_date, uploaded_date
        FROM seedmgr_seedimage
    """)
    images = cursor.fetchall()
    
    print(f"Found {len(images)} seed images to migrate")
    
    # Migrate each image
    for image in images:
        image_id = image['id']
        seed_record_id = image['seed_record_id']
        
        # Check if the parent record was migrated
        if str(seed_record_id) not in id_mapping:
            print(f"Skipping image {image_id} because parent record {seed_record_id} was not migrated")
            continue
        
        # Check if image already exists
        cursor = dest_conn.cursor()
        cursor.execute("SELECT id FROM seedmgr_seedimage WHERE id = ?", [image_id])
        existing_image = cursor.fetchone()
        
        if existing_image:
            print(f"Image with ID {image_id} already exists in destination database, skipping")
            continue
        
        # Insert new image
        cursor = dest_conn.cursor()
        cursor.execute("""
            INSERT INTO seedmgr_seedimage (
                id, seed_record_id, image, image_type, caption, taken_date, uploaded_date
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, [
            image_id, id_mapping[str(seed_record_id)], image['image'], image['image_type'], 
            image['caption'], image['taken_date'], image['uploaded_date']
        ])
        dest_conn.commit()
        print(f"Migrated seed image {image_id}")

def migrate_viability_tests(id_mapping, source_conn, dest_conn):
    """
    Migrate ViabilityTest data from source to destination database
    """
    print("Starting migration of ViabilityTest...")
    
    # Get all ViabilityTest from source database
    cursor = source_conn.cursor()
    cursor.execute("""
        SELECT id, seed_record_id, test_date, seeds_tested, seeds_germinated,
               test_method, test_conditions, days_to_germination, notes, created_date
        FROM seedmgr_viabilitytest
    """)
    tests = cursor.fetchall()
    
    print(f"Found {len(tests)} viability tests to migrate")
    
    # Migrate each test
    for test in tests:
        test_id = test['id']
        seed_record_id = test['seed_record_id']
        
        # Check if the parent record was migrated
        if str(seed_record_id) not in id_mapping:
            print(f"Skipping viability test {test_id} because parent record {seed_record_id} was not migrated")
            continue
        
        # Check if test already exists
        cursor = dest_conn.cursor()
        cursor.execute("SELECT id FROM seedmgr_viabilitytest WHERE id = ?", [test_id])
        existing_test = cursor.fetchone()
        
        if existing_test:
            print(f"Viability test with ID {test_id} already exists in destination database, skipping")
            continue
        
        # Insert new test
        cursor = dest_conn.cursor()
        cursor.execute("""
            INSERT INTO seedmgr_viabilitytest (
                id, seed_record_id, test_date, seeds_tested, seeds_germinated,
                test_method, test_conditions, days_to_germination, notes, created_date
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            test_id, id_mapping[str(seed_record_id)], test['test_date'], test['seeds_tested'], test['seeds_germinated'],
            test['test_method'], test['test_conditions'], test['days_to_germination'], test['notes'], test['created_date']
        ])
        dest_conn.commit()
        print(f"Migrated viability test {test_id}")

def main():
    # Check if database files exist
    if not os.path.exists(DEV_DB_PATH):
        print(f"Error: Source database not found at {DEV_DB_PATH}")
        return 1
        
    if not os.path.exists(PROD_DB_PATH):
        print(f"Error: Destination database not found at {PROD_DB_PATH}")
        return 1
    
    try:
        # Create connections to both databases
        source_conn = get_connection(DEV_DB_PATH)
        dest_conn = get_connection(PROD_DB_PATH)
        
        print(f"Starting migration of seedmgr data from {DEV_DB_PATH} to {PROD_DB_PATH}...")
        
        # Migrate SeedSavingRecord first
        id_mapping = migrate_seed_saving_records(source_conn, dest_conn)
        
        # Then migrate related models
        migrate_seed_images(id_mapping, source_conn, dest_conn)
        migrate_viability_tests(id_mapping, source_conn, dest_conn)
        
        # Close connections
        source_conn.close()
        dest_conn.close()
        
        print("Migration completed successfully!")
        
    except Exception as e:
        print(f"Error during migration: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
