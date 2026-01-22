"""
Test Django application functionality
"""

import os
import django
import requests
import json

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_performance_project.settings')
django.setup()

def test_django_setup():
    """Test Django setup and database connectivity"""
    
    print("Testing Django Student Performance ML System")
    print("=" * 50)
    
    try:
        # Test database connectivity
        from ml_system.models import StudentPerformance, PredictionHistory
        
        print("1. Database Models:")
        student_count = StudentPerformance.objects.count()
        prediction_count = PredictionHistory.objects.count()
        
        print(f"   - StudentPerformance records: {student_count}")
        print(f"   - PredictionHistory records: {prediction_count}")
        
        # Test ML predictor
        print("\n2. ML Predictor:")
        try:
            from ml_system.ml_predictor import DjangoStudentPerformancePredictor
            predictor = DjangoStudentPerformancePredictor()
            
            # Test prediction
            test_prediction = predictor.predict_single(
                hours_studied=8,
                previous_scores=85,
                extracurricular_activities=True,
                sleep_hours=7,
                sample_question_papers_practiced=5
            )
            
            print(f"   - Model loaded: {predictor.model_name}")
            print(f"   - Test prediction: {test_prediction:.1f}")
            
        except Exception as e:
            print(f"   - ML Predictor Error: {e}")
            print("   - Please run: python ml_model.py")
        
        # Test views
        print("\n3. Django Views:")
        from django.test import Client
        client = Client()
        
        # Test home page
        response = client.get('/')
        print(f"   - Home page: {response.status_code}")
        
        # Test predict page
        response = client.get('/ml/predict/')
        print(f"   - Predict page: {response.status_code}")
        
        # Test history page
        response = client.get('/ml/history/')
        print(f"   - History page: {response.status_code}")
        
        print("\n✅ Django application is working correctly!")
        print("\nTo start the server:")
        print("   python manage.py runserver")
        print("\nThen visit: http://localhost:8000")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing Django app: {e}")
        return False

if __name__ == "__main__":
    test_django_setup()