"""
ML Predictor for Django integration
"""

import joblib
import pandas as pd
import numpy as np
from django.conf import settings
import os


class DjangoStudentPerformancePredictor:
    """Django-integrated ML predictor for student performance"""
    
    def __init__(self):
        """Initialize the predictor with the trained model"""
        self.model_path = settings.ML_MODEL_PATH
        self._load_model()
    
    def _load_model(self):
        """Load the trained model from file"""
        try:
            if not os.path.exists(self.model_path):
                raise FileNotFoundError(f"Model file not found at {self.model_path}")
            
            self.model_data = joblib.load(self.model_path)
            self.model = self.model_data['model']
            self.scaler = self.model_data['scaler']
            self.feature_names = self.model_data['feature_names']
            self.model_name = self.model_data['model_name']
            
        except Exception as e:
            raise Exception(f"Error loading model: {str(e)}")
    
    def predict_single(self, hours_studied=None, previous_scores=None, 
                      extracurricular_activities=None, sleep_hours=None,
                      sample_question_papers_practiced=None):
        """
        Make a single prediction
        
        Args:
            hours_studied (int, optional): Hours studied per week
            previous_scores (int, optional): Previous academic scores (0-100)
            extracurricular_activities (bool, optional): Participation in activities
            sleep_hours (int, optional): Hours of sleep per night
            sample_question_papers_practiced (int, optional): Number of practice papers
        
        Returns:
            float: Predicted performance score (0-100)
        """
        
        # Default values based on dataset analysis
        defaults = {
            'hours_studied': 6,
            'previous_scores': 75,
            'extracurricular_activities': 1,
            'sleep_hours': 7,
            'sample_question_papers_practiced': 4
        }
        
        # Build input data
        input_data = {}
        input_data['hours_studied'] = hours_studied if hours_studied is not None else defaults['hours_studied']
        input_data['previous_scores'] = previous_scores if previous_scores is not None else defaults['previous_scores']
        input_data['extracurricular_activities'] = int(extracurricular_activities) if extracurricular_activities is not None else defaults['extracurricular_activities']
        input_data['sleep_hours'] = sleep_hours if sleep_hours is not None else defaults['sleep_hours']
        input_data['sample_question_papers_practiced'] = sample_question_papers_practiced if sample_question_papers_practiced is not None else defaults['sample_question_papers_practiced']
        
        # Validate inputs
        self._validate_inputs(input_data)
        
        # Calculate engineered features
        input_data['study_efficiency'] = input_data['hours_studied'] / input_data['sleep_hours']
        input_data['total_preparation'] = input_data['hours_studied'] + input_data['sample_question_papers_practiced']
        input_data['score_to_sleep_ratio'] = input_data['previous_scores'] / input_data['sleep_hours']
        
        # Create DataFrame with correct feature order
        input_df = pd.DataFrame([input_data])[self.feature_names]
        
        # Make prediction
        if self.model_name in ['Linear Regression', 'Ridge Regression', 'Lasso Regression', 'SVR']:
            input_scaled = self.scaler.transform(input_df)
            prediction = self.model.predict(input_scaled)[0]
        else:
            prediction = self.model.predict(input_df)[0]
        
        # Ensure prediction is within reasonable bounds
        return max(0, min(100, prediction))
    
    def predict_batch(self, data_list):
        """
        Make batch predictions
        
        Args:
            data_list (list): List of dictionaries with student data
        
        Returns:
            list: List of predicted scores
        """
        predictions = []
        for data in data_list:
            try:
                prediction = self.predict_single(**data)
                predictions.append(prediction)
            except Exception as e:
                predictions.append(None)
        
        return predictions
    
    def _validate_inputs(self, input_data):
        """Validate input data ranges"""
        validations = {
            'hours_studied': (0, 24, "Hours studied should be between 0 and 24"),
            'previous_scores': (0, 100, "Previous scores should be between 0 and 100"),
            'extracurricular_activities': (0, 1, "Extracurricular activities should be 0 or 1"),
            'sleep_hours': (1, 24, "Sleep hours should be between 1 and 24"),
            'sample_question_papers_practiced': (0, 20, "Practice papers should be between 0 and 20")
        }
        
        for field, (min_val, max_val, message) in validations.items():
            value = input_data[field]
            if not (min_val <= value <= max_val):
                raise ValueError(f"{message}. Got: {value}")
    
    def get_model_info(self):
        """Get information about the loaded model"""
        return {
            'model_name': self.model_name,
            'feature_names': self.feature_names,
            'model_path': str(self.model_path)
        }
    
    def get_feature_importance(self):
        """Get feature importance if available"""
        if hasattr(self.model, 'feature_importances_'):
            importance_df = pd.DataFrame({
                'feature': self.feature_names,
                'importance': self.model.feature_importances_
            }).sort_values('importance', ascending=False)
            return importance_df.to_dict('records')
        return None
    
    @staticmethod
    def get_performance_category(score):
        """Categorize performance score"""
        if score >= 85:
            return "Excellent", "success"
        elif score >= 75:
            return "Good", "info"
        elif score >= 65:
            return "Average", "warning"
        elif score >= 50:
            return "Below Average", "secondary"
        else:
            return "Needs Improvement", "danger"