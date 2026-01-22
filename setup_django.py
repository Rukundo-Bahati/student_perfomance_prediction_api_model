#!/usr/bin/env python
"""
Django Setup Script for Student Performance ML System
"""

import os
import sys
import django
from django.core.management import execute_from_command_line
import pandas as pd
import subprocess

def setup_django():
    """Setup Django project"""
    print("Setting up Django Student Performance ML System...")
    print("=" * 60)
    
    # Set Django settings
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_performance_project.settings')
    
    try:
        # Initialize Django
        django.setup()
        
        print("1. Creating database migrations...")
        execute_from_command_line(['manage.py', 'makemigrations', 'ml_system'])
        
        print("2. Applying migrations...")
        execute_from_command_line(['manage.py', 'migrate'])
        
        print("3. Loading initial data...")
        load_initial_data()
        
        print("4. Creating superuser (optional)...")
        create_superuser()
        
        print("\nDjango setup completed successfully!")
        print("\nNext steps:")
        print("1. Train the ML model: python ml_model.py")
        print("2. Start Django server: python manage.py runserver")
        print("3. Open browser: http://localhost:8000")
        
    except Exception as e:
        print(f"Error during setup: {e}")
        return False
    
    return True

def load_initial_data():
    """Load initial student performance data from CSV"""
    try:
        from ml_system.models import StudentPerformance
        
        # Check if data already exists
        if StudentPerformance.objects.exists():
            print("   Data already exists, skipping...")
            return
        
        # Load CSV data
        if os.path.exists('StudentPerformance.csv'):
            df = pd.read_csv('StudentPerformance.csv')
            
            # Clean column names
            df.columns = df.columns.str.lower().str.replace(' ', '_')
            
            # Convert Yes/No to boolean
            df['extracurricular_activities'] = df['extracurricular_activities'].map({'Yes': True, 'No': False})
            
            # Create StudentPerformance objects
            students = []
            for _, row in df.iterrows():
                student = StudentPerformance(
                    hours_studied=int(row['hours_studied']),
                    previous_scores=int(row['previous_scores']),
                    extracurricular_activities=bool(row['extracurricular_activities']),
                    sleep_hours=int(row['sleep_hours']),
                    sample_question_papers_practiced=int(row['sample_question_papers_practiced']),
                    performance_index=int(row['performance_index'])
                )
                students.append(student)
            
            # Bulk create for efficiency
            StudentPerformance.objects.bulk_create(students, batch_size=1000)
            print(f"   Loaded {len(students)} student records")
        else:
            print("   StudentPerformance.csv not found, skipping data load")
            
    except Exception as e:
        print(f"   Error loading data: {e}")

def create_superuser():
    """Create Django superuser"""
    try:
        response = input("   Create superuser? (y/n): ").lower()
        if response == 'y':
            execute_from_command_line(['manage.py', 'createsuperuser'])
    except KeyboardInterrupt:
        print("\n   Skipping superuser creation")

if __name__ == "__main__":
    setup_django()