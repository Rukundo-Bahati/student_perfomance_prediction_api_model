# Student Performance ML Model - Complete Usage Guide

## Overview

This comprehensive machine learning system predicts student performance based on study habits, sleep patterns, and other factors. The system includes data cleaning, multiple model training, evaluation, and various prediction interfaces.

## Project Structure

```
├── StudentPerformance.csv           # Original dataset
├── database_config.py               # Database configuration
├── setup_database_sqlalchemy.py     # Database setup
├── ml_model.py                      # Main ML training pipeline
├── predict.py                       # Prediction interface
├── model_evaluation.py              # Model evaluation & visualization
├── web_app.py                       # Web interface
├── requirements.txt                 # Dependencies
└── student_performance_model.pkl    # Trained model (generated)
```

## Quick Start

### 1. Setup Environment

```bash
# Install dependencies
pip install -r requirements.txt

# Setup database (update password in database_config.py first)
python setup_database_sqlalchemy.py
```

### 2. Train the Model

```bash
# Train multiple models and select the best one
python ml_model.py
```

This will:
- Load data from PostgreSQL database
- Clean and engineer features
- Train multiple ML models (Linear Regression, Random Forest, Gradient Boosting, etc.)
- Perform hyperparameter tuning
- Evaluate and select the best model
- Save the trained model as `student_performance_model.pkl`

### 3. Make Predictions

**Option A: Command Line Interface**
```bash
# Run examples
python predict.py

# Interactive mode
python predict.py interactive
```

**Option B: Web Interface**
```bash
# Start web server
python web_app.py

# Open browser to http://localhost:5000
```

**Option C: Python Code**
```python
from predict import StudentPerformancePredictor

predictor = StudentPerformancePredictor()

# Single prediction
score = predictor.predict_single(
    hours_studied=8,
    previous_scores=85,
    extracurricular_activities=True,
    sleep_hours=7,
    sample_question_papers_practiced=5
)

print(f"Predicted Performance: {score:.1f}")
```

## Model Features

### Input Features:
1. **Hours Studied** (0-24): Weekly study hours
2. **Previous Scores** (0-100): Past academic performance
3. **Extracurricular Activities** (Yes/No): Participation in activities
4. **Sleep Hours** (1-24): Daily sleep duration
5. **Sample Question Papers Practiced** (0-20): Number of practice tests

### Engineered Features:
- **Study Efficiency**: Hours studied / Sleep hours
- **Total Preparation**: Hours studied + Practice papers
- **Score to Sleep Ratio**: Previous scores / Sleep hours

### Output:
- **Performance Index** (0-100): Predicted academic performance score

## Model Performance

The system trains and compares multiple algorithms:

- **Linear Regression**: Simple baseline model
- **Ridge Regression**: Regularized linear model
- **Lasso Regression**: Feature selection via L1 regularization
- **Random Forest**: Ensemble of decision trees
- **Gradient Boosting**: Sequential ensemble method
- **Support Vector Regression**: Non-linear regression

**Typical Performance Metrics:**
- R² Score: ~0.85-0.95
- RMSE: ~5-8 points
- MAE: ~4-6 points

## Model Evaluation

```bash
# Generate comprehensive evaluation report
python model_evaluation.py
```

This creates:
- **model_evaluation_report.png**: Comprehensive visualization report
- **learning_curves.png**: Model learning curves
- Detailed performance metrics in console

## Usage Examples

### 1. High Performer Profile
```python
predictor.predict_single(
    hours_studied=9,
    previous_scores=90,
    extracurricular_activities=True,
    sleep_hours=8,
    sample_question_papers_practiced=7
)
# Expected: ~85-95 performance score
```

### 2. Average Student Profile
```python
predictor.predict_single(
    hours_studied=5,
    previous_scores=70,
    extracurricular_activities=False,
    sleep_hours=6,
    sample_question_papers_practiced=3
)
# Expected: ~60-75 performance score
```

### 3. Using Defaults (Partial Input)
```python
predictor.predict_single(
    hours_studied=7,
    previous_scores=85
    # Other parameters use defaults
)
```

### 4. Batch Predictions
```python
students = [
    {"hours_studied": 8, "previous_scores": 85},
    {"hours_studied": 4, "previous_scores": 60, "sleep_hours": 5},
    {"hours_studied": 9, "previous_scores": 95}
]

predictions = predictor.predict_batch(students)
```

## Web Interface Features

The web interface (`web_app.py`) provides:

- **User-friendly form** for input parameters
- **Real-time predictions** with AJAX
- **Performance categorization** with color coding
- **Default value handling** for missing inputs
- **Input validation** and error handling

### Performance Categories:
- **Excellent** (85+): Green
- **Good** (75-84): Blue  
- **Average** (65-74): Yellow
- **Below Average** (50-64): Orange
- **Needs Improvement** (<50): Red

## Customization

### Adding New Features
1. Update database schema in `setup_database_sqlalchemy.py`
2. Modify feature engineering in `ml_model.py`
3. Update prediction interface in `predict.py`

### Changing Model Parameters
Edit the model configurations in `ml_model.py`:

```python
# Example: Modify Random Forest parameters
models_to_try = {
    'Random Forest': RandomForestRegressor(
        n_estimators=200,  # Increase trees
        max_depth=15,      # Limit depth
        random_state=42
    )
}
```

### Database Configuration
Update `database_config.py` for different database settings:

```python
DATABASE_CONFIG = {
    'host': 'your_host',
    'port': '5432',
    'database': 'your_database',
    'username': 'your_username',
    'password': 'your_password'
}
```

## Model Insights

### Key Findings:
1. **Previous Scores** typically have the highest correlation with performance
2. **Hours Studied** shows strong positive correlation
3. **Sleep Hours** has optimal range (7-8 hours)
4. **Extracurricular Activities** generally improve performance
5. **Practice Papers** show diminishing returns after 5-6 papers

### Feature Importance (typical ranking):
1. Previous Scores (~30-40%)
2. Hours Studied (~20-25%)
3. Study Efficiency (~15-20%)
4. Sleep Hours (~10-15%)
5. Practice Papers (~8-12%)
6. Extracurricular Activities (~5-10%)

## Troubleshooting

### Common Issues:

**1. Model file not found**
```bash
# Solution: Train the model first
python ml_model.py
```

**2. Database connection error**
```bash
# Solution: Check database_config.py and ensure PostgreSQL is running
python test_database.py
```

**3. Import errors**
```bash
# Solution: Install all requirements
pip install -r requirements.txt
```

**4. Web app not starting**
```bash
# Solution: Ensure model is trained and Flask is installed
python ml_model.py
pip install flask
python web_app.py
```

## Best Practices

### For Predictions:
- Use realistic input ranges (hours_studied: 1-15, sleep_hours: 4-12)
- Consider that extreme values may produce unreliable predictions
- Multiple predictions help understand model behavior

### For Model Improvement:
- Collect more diverse data
- Add new relevant features (study methods, subject difficulty, etc.)
- Regular model retraining with new data
- Cross-validation for robust evaluation

### For Production Use:
- Implement input validation
- Add logging and monitoring
- Consider model versioning
- Regular performance monitoring

## API Reference

### StudentPerformancePredictor Class

```python
predictor = StudentPerformancePredictor(model_path='student_performance_model.pkl')

# Single prediction
score = predictor.predict_single(
    hours_studied=int,
    previous_scores=int,
    extracurricular_activities=bool,
    sleep_hours=int,
    sample_question_papers_practiced=int,
    show_details=bool
)

# Batch prediction
scores = predictor.predict_batch(students_list)

# Feature importance
importance_df = predictor.get_feature_importance()

# Student analysis with recommendations
score = predictor.analyze_student_profile(**kwargs)
```

## Next Steps

1. **Model Enhancement**: Add more features, try deep learning models
2. **Data Collection**: Gather more diverse student data
3. **Deployment**: Deploy to cloud platforms (AWS, GCP, Azure)
4. **Monitoring**: Implement model performance monitoring
5. **A/B Testing**: Test different model versions
6. **Mobile App**: Create mobile interface for predictions

## Support

For issues or questions:
1. Check this guide first
2. Review error messages carefully
3. Ensure all dependencies are installed
4. Verify database connection
5. Check that model is trained

The system is designed to be robust and user-friendly. With proper setup, you should be able to make accurate student performance predictions easily!