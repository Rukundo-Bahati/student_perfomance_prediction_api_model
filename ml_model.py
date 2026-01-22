"""
Student Performance Prediction Model
Complete ML pipeline: data loading, cleaning, training, evaluation, and prediction
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.svm import SVR
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.pipeline import Pipeline
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from database_config import create_engine_connection
import warnings
warnings.filterwarnings('ignore')

class StudentPerformanceModel:
    """
    Complete ML model for predicting student performance
    """
    
    def __init__(self):
        self.models = {}
        self.best_model = None
        self.scaler = StandardScaler()
        self.feature_names = None
        self.model_scores = {}
        
    def load_data_from_db(self):
        """
        Load data from PostgreSQL database
        """
        try:
            print("Loading data from database...")
            engine = create_engine_connection()
            
            query = """
            SELECT hours_studied, previous_scores, extracurricular_activities, 
                   sleep_hours, sample_question_papers_practiced, performance_index
            FROM student_performance
            """
            
            df = pd.read_sql_query(query, engine)
            print(f"Loaded {len(df)} records from database")
            return df
            
        except Exception as e:
            print(f"Error loading data: {e}")
            return None
    
    def clean_and_prepare_data(self, df):
        """
        Clean and prepare data for ML
        """
        print("Cleaning and preparing data...")
        
        # Check for missing values
        print(f"Missing values: {df.isnull().sum().sum()}")
        
        # Remove any rows with missing values
        df_clean = df.dropna()
        
        # Convert boolean to numeric
        df_clean['extracurricular_activities'] = df_clean['extracurricular_activities'].astype(int)
        
        # Feature engineering
        df_clean['study_efficiency'] = df_clean['hours_studied'] / df_clean['sleep_hours']
        df_clean['study_efficiency'] = df_clean['study_efficiency'].replace([np.inf, -np.inf], 0)
        
        df_clean['total_preparation'] = (df_clean['hours_studied'] + 
                                       df_clean['sample_question_papers_practiced'])
        
        df_clean['score_to_sleep_ratio'] = df_clean['previous_scores'] / df_clean['sleep_hours']
        df_clean['score_to_sleep_ratio'] = df_clean['score_to_sleep_ratio'].replace([np.inf, -np.inf], 0)
        
        # Define features and target
        feature_columns = [
            'hours_studied', 'previous_scores', 'extracurricular_activities',
            'sleep_hours', 'sample_question_papers_practiced',
            'study_efficiency', 'total_preparation', 'score_to_sleep_ratio'
        ]
        
        X = df_clean[feature_columns]
        y = df_clean['performance_index']
        
        self.feature_names = feature_columns
        
        print(f"Data prepared: {X.shape[0]} samples, {X.shape[1]} features")
        print(f"Features: {feature_columns}")
        
        return X, y, df_clean
    
    def explore_data(self, df):
        """
        Perform exploratory data analysis
        """
        print("\nData Exploration:")
        print("=" * 50)
        
        # Basic statistics
        print("\nBasic Statistics:")
        print(df.describe())
        
        # Correlation analysis
        print("\nFeature Correlations with Performance Index:")
        correlations = df.corr()['performance_index'].sort_values(ascending=False)
        print(correlations)
        
        # Distribution analysis
        print(f"\nPerformance Index Distribution:")
        print(f"Mean: {df['performance_index'].mean():.2f}")
        print(f"Std: {df['performance_index'].std():.2f}")
        print(f"Min: {df['performance_index'].min()}")
        print(f"Max: {df['performance_index'].max()}")
        
        return correlations
    
    def train_models(self, X, y):
        """
        Train multiple ML models and compare performance
        """
        print("\nTraining Multiple Models...")
        print("=" * 50)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Define models to try
        models_to_try = {
            'Linear Regression': LinearRegression(),
            'Ridge Regression': Ridge(alpha=1.0),
            'Lasso Regression': Lasso(alpha=1.0),
            'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42),
            'Gradient Boosting': GradientBoostingRegressor(n_estimators=100, random_state=42),
            'SVR': SVR(kernel='rbf', C=1.0)
        }
        
        # Train and evaluate each model
        results = {}
        
        for name, model in models_to_try.items():
            print(f"\nTraining {name}...")
            
            # Use scaled data for linear models and SVR
            if name in ['Linear Regression', 'Ridge Regression', 'Lasso Regression', 'SVR']:
                model.fit(X_train_scaled, y_train)
                y_pred = model.predict(X_test_scaled)
                
                # Cross-validation
                cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5, scoring='r2')
            else:
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)
                
                # Cross-validation
                cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='r2')
            
            # Calculate metrics
            mse = mean_squared_error(y_test, y_pred)
            mae = mean_absolute_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)
            rmse = np.sqrt(mse)
            
            results[name] = {
                'model': model,
                'mse': mse,
                'mae': mae,
                'r2': r2,
                'rmse': rmse,
                'cv_mean': cv_scores.mean(),
                'cv_std': cv_scores.std(),
                'predictions': y_pred
            }
            
            print(f"  R² Score: {r2:.4f}")
            print(f"  RMSE: {rmse:.4f}")
            print(f"  MAE: {mae:.4f}")
            print(f"  CV R² Mean: {cv_scores.mean():.4f} (±{cv_scores.std():.4f})")
        
        self.models = results
        self.X_test = X_test
        self.y_test = y_test
        self.X_test_scaled = X_test_scaled
        
        # Find best model
        best_model_name = max(results.keys(), key=lambda k: results[k]['r2'])
        self.best_model_name = best_model_name
        self.best_model = results[best_model_name]['model']
        
        print(f"\nBest Model: {best_model_name}")
        print(f"   R² Score: {results[best_model_name]['r2']:.4f}")
        print(f"   RMSE: {results[best_model_name]['rmse']:.4f}")
        
        return results
    
    def hyperparameter_tuning(self, X, y):
        """
        Perform hyperparameter tuning for the best models
        """
        print(f"\nHyperparameter Tuning for Top Models...")
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Random Forest tuning
        rf_params = {
            'n_estimators': [50, 100, 200],
            'max_depth': [10, 20, None],
            'min_samples_split': [2, 5, 10],
            'min_samples_leaf': [1, 2, 4]
        }
        
        print("Tuning Random Forest...")
        rf_grid = GridSearchCV(
            RandomForestRegressor(random_state=42),
            rf_params,
            cv=3,
            scoring='r2',
            n_jobs=-1
        )
        rf_grid.fit(X_train, y_train)
        
        # Gradient Boosting tuning
        gb_params = {
            'n_estimators': [50, 100, 200],
            'learning_rate': [0.05, 0.1, 0.2],
            'max_depth': [3, 5, 7]
        }
        
        print("Tuning Gradient Boosting...")
        gb_grid = GridSearchCV(
            GradientBoostingRegressor(random_state=42),
            gb_params,
            cv=3,
            scoring='r2',
            n_jobs=-1
        )
        gb_grid.fit(X_train, y_train)
        
        # Compare tuned models
        tuned_models = {
            'Tuned Random Forest': rf_grid.best_estimator_,
            'Tuned Gradient Boosting': gb_grid.best_estimator_
        }
        
        best_tuned_score = 0
        best_tuned_model = None
        best_tuned_name = None
        
        for name, model in tuned_models.items():
            y_pred = model.predict(X_test)
            r2 = r2_score(y_test, y_pred)
            
            print(f"{name} R² Score: {r2:.4f}")
            
            if r2 > best_tuned_score:
                best_tuned_score = r2
                best_tuned_model = model
                best_tuned_name = name
        
        # Update best model if tuned version is better
        if best_tuned_score > self.models[self.best_model_name]['r2']:
            self.best_model = best_tuned_model
            self.best_model_name = best_tuned_name
            print(f"\nUpdated Best Model: {best_tuned_name} (R²: {best_tuned_score:.4f})")
        
        return tuned_models
    
    def evaluate_model(self):
        """
        Detailed evaluation of the best model
        """
        print(f"\nDetailed Evaluation of {self.best_model_name}")
        print("=" * 60)
        
        # Make predictions
        if self.best_model_name in ['Linear Regression', 'Ridge Regression', 'Lasso Regression', 'SVR']:
            y_pred = self.best_model.predict(self.X_test_scaled)
        else:
            y_pred = self.best_model.predict(self.X_test)
        
        # Calculate metrics
        mse = mean_squared_error(self.y_test, y_pred)
        mae = mean_absolute_error(self.y_test, y_pred)
        r2 = r2_score(self.y_test, y_pred)
        rmse = np.sqrt(mse)
        
        print(f"Performance Metrics:")
        print(f"   R² Score: {r2:.4f}")
        print(f"   RMSE: {rmse:.4f}")
        print(f"   MAE: {mae:.4f}")
        print(f"   MSE: {mse:.4f}")
        
        # Feature importance (if available)
        if hasattr(self.best_model, 'feature_importances_'):
            print(f"\nFeature Importance:")
            importance_df = pd.DataFrame({
                'feature': self.feature_names,
                'importance': self.best_model.feature_importances_
            }).sort_values('importance', ascending=False)
            
            for _, row in importance_df.iterrows():
                print(f"   {row['feature']}: {row['importance']:.4f}")
        
        return {
            'r2': r2,
            'rmse': rmse,
            'mae': mae,
            'mse': mse,
            'predictions': y_pred,
            'actual': self.y_test
        }
    
    def save_model(self, filename='student_performance_model.pkl'):
        """
        Save the trained model and scaler
        """
        model_data = {
            'model': self.best_model,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'model_name': self.best_model_name
        }
        
        joblib.dump(model_data, filename)
        print(f"Model saved as {filename}")
    
    def predict(self, **kwargs):
        """
        Make predictions with new data
        
        Parameters can be passed as keyword arguments:
        - hours_studied: int
        - previous_scores: int  
        - extracurricular_activities: bool or int (0/1)
        - sleep_hours: int
        - sample_question_papers_practiced: int
        """
        
        # Default values (you can adjust these based on your data analysis)
        defaults = {
            'hours_studied': 6,
            'previous_scores': 75,
            'extracurricular_activities': 1,
            'sleep_hours': 7,
            'sample_question_papers_practiced': 4
        }
        
        # Update defaults with provided values
        input_data = defaults.copy()
        input_data.update(kwargs)
        
        # Convert boolean to int if needed
        if isinstance(input_data['extracurricular_activities'], bool):
            input_data['extracurricular_activities'] = int(input_data['extracurricular_activities'])
        
        # Calculate engineered features
        input_data['study_efficiency'] = input_data['hours_studied'] / input_data['sleep_hours']
        input_data['total_preparation'] = (input_data['hours_studied'] + 
                                         input_data['sample_question_papers_practiced'])
        input_data['score_to_sleep_ratio'] = input_data['previous_scores'] / input_data['sleep_hours']
        
        # Create DataFrame with correct feature order
        input_df = pd.DataFrame([input_data])[self.feature_names]
        
        # Make prediction
        if self.best_model_name in ['Linear Regression', 'Ridge Regression', 'Lasso Regression', 'SVR']:
            input_scaled = self.scaler.transform(input_df)
            prediction = self.best_model.predict(input_scaled)[0]
        else:
            prediction = self.best_model.predict(input_df)[0]
        
        return prediction, input_data

def main():
    """
    Main function to run the complete ML pipeline
    """
    print("Student Performance Prediction Model")
    print("=" * 50)
    
    # Initialize model
    model = StudentPerformanceModel()
    
    # Load data
    df = model.load_data_from_db()
    if df is None:
        print("Failed to load data. Please check database connection.")
        return
    
    # Clean and prepare data
    X, y, df_clean = model.clean_and_prepare_data(df)
    
    # Explore data
    correlations = model.explore_data(df_clean)
    
    # Train models
    results = model.train_models(X, y)
    
    # Hyperparameter tuning
    tuned_models = model.hyperparameter_tuning(X, y)
    
    # Evaluate best model
    evaluation = model.evaluate_model()
    
    # Save model
    model.save_model()
    
    print("\nModel Training Complete!")
    print(f"Best Model: {model.best_model_name}")
    print(f"R² Score: {evaluation['r2']:.4f}")
    
    # Example predictions
    print("\nExample Predictions:")
    print("=" * 30)
    
    examples = [
        {"hours_studied": 8, "previous_scores": 85, "extracurricular_activities": True, 
         "sleep_hours": 7, "sample_question_papers_practiced": 5},
        {"hours_studied": 4, "previous_scores": 60, "extracurricular_activities": False, 
         "sleep_hours": 5, "sample_question_papers_practiced": 2},
        {"hours_studied": 9, "previous_scores": 95, "extracurricular_activities": True, 
         "sleep_hours": 8, "sample_question_papers_practiced": 8}
    ]
    
    for i, example in enumerate(examples, 1):
        prediction, input_data = model.predict(**example)
        print(f"\nExample {i}:")
        print(f"  Input: {example}")
        print(f"  Predicted Performance: {prediction:.1f}")
    
    return model

if __name__ == "__main__":
    model = main()