"""
Django management command to load student data from CSV
"""

from django.core.management.base import BaseCommand
from django.db import transaction
from ml_system.models import StudentPerformance
import pandas as pd
import os


class Command(BaseCommand):
    help = 'Load student performance data from CSV file'

    def add_arguments(self, parser):
        parser.add_argument(
            '--csv-file',
            type=str,
            default='StudentPerformance.csv',
            help='Path to CSV file (default: StudentPerformance.csv)'
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before loading'
        )

    def handle(self, *args, **options):
        csv_file = options['csv_file']
        clear_data = options['clear']

        if not os.path.exists(csv_file):
            self.stdout.write(
                self.style.ERROR(f'CSV file not found: {csv_file}')
            )
            return

        try:
            # Clear existing data if requested
            if clear_data:
                count = StudentPerformance.objects.count()
                StudentPerformance.objects.all().delete()
                self.stdout.write(
                    self.style.WARNING(f'Cleared {count} existing records')
                )

            # Check if data already exists
            if StudentPerformance.objects.exists() and not clear_data:
                self.stdout.write(
                    self.style.WARNING('Data already exists. Use --clear to replace it.')
                )
                return

            # Load CSV data
            self.stdout.write(f'Loading data from {csv_file}...')
            df = pd.read_csv(csv_file)

            # Clean column names
            df.columns = df.columns.str.lower().str.replace(' ', '_')

            # Convert Yes/No to boolean
            df['extracurricular_activities'] = df['extracurricular_activities'].map({
                'Yes': True, 'No': False
            })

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
            with transaction.atomic():
                StudentPerformance.objects.bulk_create(students, batch_size=1000)

            self.stdout.write(
                self.style.SUCCESS(f'Successfully loaded {len(students)} student records')
            )

        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error loading data: {e}')
            )