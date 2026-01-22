# Student Performance Predictor - Django ML System

A comprehensive Django web application that predicts student academic performance using machine learning based on study habits, sleep patterns, and extracurricular activities.

## Features

- **Single Predictions**: Get instant performance predictions for individual students
- **Batch Predictions**: Upload CSV files for multiple student predictions
- **Data Management**: View and add student performance data
- **Prediction History**: Track all predictions with detailed analytics
- **Model Information**: View ML model details and feature importance
- **Admin Interface**: Django admin for data management
- **REST API**: JSON API endpoints for integration

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Your `.env` file is already configured:
```bash
DB_NAME=student_performance
DB_USER=postgres
DB_PASSWORD=12345
DB_HOST=localhost
DB_PORT=5432
SECRET_KEY=django-insecure-your-secret-key-change-in-production
DEBUG=True
```

### 3. Setup Django Project

```bash
# Run the setup script
python setup_django.py
```

This will:
- Create database migrations
- Apply migrations to PostgreSQL
- Load initial data from StudentPerformance.csv
- Optionally create a superuser

### 4. Train the ML Model

```bash
# Train the machine learning model
python ml_model.py
```

### 5. Start the Server

```bash
# Start Django development server
python manage.py runserver
```

Visit: http://localhost:8000



### Web Interface

1. **Home Page** (`/`): Overview and navigation
2. **Predict** (`/ml/predict/`): Single student prediction
3. **Batch Predict** (`/ml/batch-predict/`): CSV upload for multiple predictions
4. **History** (`/ml/history/`): View prediction history and statistics
5. **Data** (`/ml/data/`): View student performance data
6. **Add Data** (`/ml/add-data/`): Add new student records
7. **Model Info** (`/ml/model-info/`): ML model details and feature importance

### API Endpoints

**Predict Performance:**
```bash
POST /ml/api/predict/
Content-Type: application/json

{
    "hours_studied": 8,
    "previous_scores": 85,
    "extracurricular_activities": true,
    "sleep_hours": 7,
    "sample_question_papers_practiced": 5
}
```

**Response:**
```json
{
    "success": true,
    "predicted_score": 87.3,
    "category": "Excellent",
    "category_class": "success"
}
```

### Admin Interface

Access Django admin at: http://localhost:8000/admin/

- Manage student performance data
- View prediction history
- User management
- System administration

## Model Features

### Input Parameters:
- **Hours Studied** (0-24): Weekly study hours
- **Previous Scores** (0-100): Past academic performance
- **Extracurricular Activities** (Yes/No): Activity participation
- **Sleep Hours** (1-24): Daily sleep duration
- **Practice Papers** (0-20): Number of practice tests completed

### Performance Categories:
- **Excellent** (85+): Outstanding performance expected
- **Good** (75-84): Above average performance
- **Average** (65-74): Satisfactory performance
- **Below Average** (50-64): Needs improvement
- **Needs Improvement** (<50): Significant improvement required

## Database Models

### StudentPerformance
Stores actual student performance data for training and analysis.

### PredictionHistory
Tracks all predictions made through the system with timestamps and model information.

## Management Commands

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files (for production)
python manage.py collectstatic

# Run development server
python manage.py runserver

# Django shell
python manage.py shell
```

## Development

### Adding New Features

1. **Models**: Update `ml_system/models.py`
2. **Views**: Add views in `ml_system/views.py`
3. **Templates**: Create HTML templates in `ml_system/templates/ml_system/`
4. **URLs**: Update `ml_system/urls.py`
5. **Forms**: Add forms in `ml_system/forms.py`

### Model Retraining

```bash
# Retrain with new data
python ml_model.py

# The new model will automatically be used by Django
```

## Production Deployment

### Environment Variables
Update `.env` for production:
```bash
DEBUG=False
SECRET_KEY=your-production-secret-key
DB_HOST=your-production-db-host
DB_PASSWORD=your-production-db-password
```

### Static Files
```bash
python manage.py collectstatic
```

### Database
Ensure PostgreSQL is properly configured for production use.

## Troubleshooting

### Common Issues:

**1. Database Connection Error**
- Check PostgreSQL is running
- Verify credentials in `.env` file
- Ensure database exists

**2. Model Not Found**
- Run `python ml_model.py` to train the model
- Check `student_performance_model.pkl` exists

**3. Migration Issues**
```bash
python manage.py makemigrations ml_system
python manage.py migrate
```

**4. Static Files Not Loading**
```bash
python manage.py collectstatic
```

## API Integration

### Python Example:
```python
import requests

url = "http://localhost:8000/ml/api/predict/"
data = {
    "hours_studied": 8,
    "previous_scores": 85,
    "extracurricular_activities": True,
    "sleep_hours": 7,
    "sample_question_papers_practiced": 5
}

response = requests.post(url, json=data)
result = response.json()
print(f"Predicted Score: {result['predicted_score']}")
```

### JavaScript Example:
```javascript
fetch('/ml/api/predict/', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify({
        hours_studied: 8,
        previous_scores: 85,
        extracurricular_activities: true,
        sleep_hours: 7,
        sample_question_papers_practiced: 5
    })
})
.then(response => response.json())
.then(data => {
    console.log('Predicted Score:', data.predicted_score);
});
```

## Support

The system is designed to be robust and user-friendly. For issues:

1. Check this README
2. Verify environment configuration
3. Ensure all dependencies are installed
4. Check Django logs for detailed error messages

Your Django ML system is now ready for production use!