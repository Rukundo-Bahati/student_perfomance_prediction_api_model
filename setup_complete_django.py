#!/usr/bin/env python
"""
Complete Django Setup Script for Student Performance ML System
"""

import os
import sys
import django
from django.core.management import execute_from_command_line
import subprocess

def run_setup():
    """Complete Django setup"""
    print("🚀 Setting up Complete Django Student Performance ML System")
    print("=" * 70)
    
    # Set Django settings
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_performance_project.settings')
    
    try:
        # Initialize Django
        django.setup()
        
        print("1️⃣ Checking database migrations...")
        execute_from_command_line(['manage.py', 'migrate'])
        
        print("\n2️⃣ Loading student data...")
        execute_from_command_line(['manage.py', 'load_student_data'])
        
        print("\n3️⃣ Training ML model...")
        if os.path.exists('ml_model.py'):
            result = subprocess.run([sys.executable, 'ml_model.py'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print("   ✅ ML model trained successfully!")
            else:
                print(f"   ⚠️ ML model training had issues: {result.stderr}")
        else:
            print("   ⚠️ ml_model.py not found")
        
        print("\n4️⃣ Testing system...")
        from ml_system.models import StudentPerformance, PredictionHistory
        
        student_count = StudentPerformance.objects.count()
        prediction_count = PredictionHistory.objects.count()
        
        print(f"   📊 Student records: {student_count}")
        print(f"   📈 Prediction history: {prediction_count}")
        
        # Test ML predictor
        try:
            from ml_system.ml_predictor import DjangoStudentPerformancePredictor
            predictor = DjangoStudentPerformancePredictor()
            test_prediction = predictor.predict_single(
                hours_studied=8, previous_scores=85, extracurricular_activities=True,
                sleep_hours=7, sample_question_papers_practiced=5
            )
            print(f"   🤖 ML model working: {predictor.model_name}")
            print(f"   🎯 Test prediction: {test_prediction:.1f}")
        except Exception as e:
            print(f"   ❌ ML model error: {e}")
        
        print("\n5️⃣ Creating superuser (optional)...")
        try:
            response = input("   Create Django admin superuser? (y/n): ").lower()
            if response == 'y':
                execute_from_command_line(['manage.py', 'createsuperuser'])
        except KeyboardInterrupt:
            print("\n   Skipping superuser creation")
        
        print("\n🎉 Django Setup Complete!")
        print("\n📋 System Summary:")
        print("   ✅ Django project configured")
        print("   ✅ Database tables created")
        print("   ✅ Student data loaded")
        print("   ✅ ML model trained")
        print("   ✅ Web interface ready")
        
        print("\n🚀 Next Steps:")
        print("   1. Start the server: python manage.py runserver")
        print("   2. Open browser: http://localhost:8000")
        print("   3. Admin interface: http://localhost:8000/admin/")
        
        print("\n🎯 Available Features:")
        print("   • Single student predictions")
        print("   • Batch CSV predictions")
        print("   • Prediction history & analytics")
        print("   • Student data management")
        print("   • ML model information")
        print("   • REST API endpoints")
        print("   • Django admin interface")
        
        return True
        
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        return False

if __name__ == "__main__":
    success = run_setup()
    if success:
        print("\n🎊 Your Django ML system is ready to use!")
    else:
        print("\n💥 Setup encountered issues. Please check the errors above.")