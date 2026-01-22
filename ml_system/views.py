from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Avg, Count
from .forms import StudentPredictionForm, StudentPerformanceForm, BatchPredictionForm
from .models import StudentPerformance, PredictionHistory
from .ml_predictor import DjangoStudentPerformancePredictor
import json
import csv
import io


def home_view(request):
    """Home page with navigation"""
    return render(request, 'ml_system/home.html')


def predict_view(request):
    """Main prediction page"""
    form = StudentPredictionForm()
    prediction = None
    category = None
    category_class = None
    
    if request.method == 'POST':
        form = StudentPredictionForm(request.POST)
        if form.is_valid():
            try:
                predictor = DjangoStudentPerformancePredictor()
                
                prediction = predictor.predict_single(
                    hours_studied=form.cleaned_data.get('hours_studied'),
                    previous_scores=form.cleaned_data.get('previous_scores'),
                    extracurricular_activities=form.cleaned_data.get('extracurricular_activities'),
                    sleep_hours=form.cleaned_data.get('sleep_hours'),
                    sample_question_papers_practiced=form.cleaned_data.get('sample_question_papers_practiced')
                )
                
                category, category_class = DjangoStudentPerformancePredictor.get_performance_category(prediction)
                
                # Save prediction history
                PredictionHistory.objects.create(
                    hours_studied=form.cleaned_data.get('hours_studied') or 6,
                    previous_scores=form.cleaned_data.get('previous_scores') or 75,
                    extracurricular_activities=form.cleaned_data.get('extracurricular_activities') if form.cleaned_data.get('extracurricular_activities') is not None else True,
                    sleep_hours=form.cleaned_data.get('sleep_hours') or 7,
                    sample_question_papers_practiced=form.cleaned_data.get('sample_question_papers_practiced') or 4,
                    predicted_score=prediction,
                    model_used=predictor.model_name
                )
                
                messages.success(request, f'Prediction completed successfully! Score: {prediction:.1f}')
                    
            except Exception as e:
                messages.error(request, f"Prediction error: {str(e)}")
    
    return render(request, 'ml_system/predict.html', {
        'form': form,
        'prediction': prediction,
        'category': category,
        'category_class': category_class
    })


def batch_predict_view(request):
    """Batch prediction via CSV upload"""
    form = BatchPredictionForm()
    results = None
    stats = None
    
    if request.method == 'POST':
        form = BatchPredictionForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                csv_file = request.FILES['csv_file']
                
                # Read CSV
                decoded_file = csv_file.read().decode('utf-8')
                csv_data = csv.DictReader(io.StringIO(decoded_file))
                
                predictor = DjangoStudentPerformancePredictor()
                results = []
                successful_predictions = []
                
                for row in csv_data:
                    try:
                        # Convert string values to appropriate types
                        data = {
                            'hours_studied': int(row.get('hours_studied', 6)) if row.get('hours_studied') else None,
                            'previous_scores': int(row.get('previous_scores', 75)) if row.get('previous_scores') else None,
                            'extracurricular_activities': row.get('extracurricular_activities', '').lower() == 'true' if row.get('extracurricular_activities') else None,
                            'sleep_hours': int(row.get('sleep_hours', 7)) if row.get('sleep_hours') else None,
                            'sample_question_papers_practiced': int(row.get('sample_question_papers_practiced', 4)) if row.get('sample_question_papers_practiced') else None,
                        }
                        
                        prediction = predictor.predict_single(**data)
                        category, category_class = DjangoStudentPerformancePredictor.get_performance_category(prediction)
                        
                        result = {
                            'input': data,
                            'prediction': prediction,
                            'category': category,
                            'category_class': category_class
                        }
                        results.append(result)
                        successful_predictions.append(prediction)
                        
                        # Save to history
                        PredictionHistory.objects.create(
                            hours_studied=data.get('hours_studied') or 6,
                            previous_scores=data.get('previous_scores') or 75,
                            extracurricular_activities=data.get('extracurricular_activities') if data.get('extracurricular_activities') is not None else True,
                            sleep_hours=data.get('sleep_hours') or 7,
                            sample_question_papers_practiced=data.get('sample_question_papers_practiced') or 4,
                            predicted_score=prediction,
                            model_used=predictor.model_name
                        )
                        
                    except Exception as e:
                        results.append({
                            'input': row,
                            'error': str(e)
                        })
                
                # Calculate statistics
                if successful_predictions:
                    stats = {
                        'total_processed': len(results),
                        'successful': len(successful_predictions),
                        'errors': len(results) - len(successful_predictions),
                        'avg_score': sum(successful_predictions) / len(successful_predictions),
                        'success_rate': (len(successful_predictions) / len(results)) * 100
                    }
                
                messages.success(request, f'Batch prediction completed! Processed {len(results)} records.')
                
            except Exception as e:
                messages.error(request, f"Error processing CSV: {str(e)}")
    
    return render(request, 'ml_system/batch_predict.html', {
        'form': form,
        'results': results,
        'stats': stats
    })


def history_view(request):
    """View prediction history"""
    predictions = PredictionHistory.objects.all()
    
    # Pagination
    paginator = Paginator(predictions, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Statistics
    stats = {
        'total_predictions': predictions.count(),
        'avg_predicted_score': predictions.aggregate(Avg('predicted_score'))['predicted_score__avg'] or 0,
        'category_distribution': {}
    }
    
    # Calculate category distribution
    for prediction in predictions:
        category = prediction.performance_category
        stats['category_distribution'][category] = stats['category_distribution'].get(category, 0) + 1
    
    return render(request, 'ml_system/history.html', {
        'page_obj': page_obj,
        'stats': stats
    })


def add_data_view(request):
    """Add actual student performance data"""
    form = StudentPerformanceForm()
    
    if request.method == 'POST':
        form = StudentPerformanceForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student performance data added successfully!')
            return redirect('ml_system:add_data')
    
    return render(request, 'ml_system/add_data.html', {
        'form': form
    })


def data_view(request):
    """View actual student performance data"""
    students = StudentPerformance.objects.all()
    
    # Pagination
    paginator = Paginator(students, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Statistics
    stats = {
        'total_students': students.count(),
        'avg_performance': students.aggregate(Avg('performance_index'))['performance_index__avg'] or 0,
        'avg_hours_studied': students.aggregate(Avg('hours_studied'))['hours_studied__avg'] or 0,
        'with_extracurricular': students.filter(extracurricular_activities=True).count(),
        'excellent_count': students.filter(performance_index__gte=85).count(),
        'good_count': students.filter(performance_index__gte=75, performance_index__lt=85).count(),
        'average_count': students.filter(performance_index__gte=65, performance_index__lt=75).count(),
        'below_avg_count': students.filter(performance_index__gte=50, performance_index__lt=65).count(),
        'poor_count': students.filter(performance_index__lt=50).count(),
    }
    
    return render(request, 'ml_system/data.html', {
        'page_obj': page_obj,
        'stats': stats
    })


def model_info_view(request):
    """Display model information"""
    try:
        predictor = DjangoStudentPerformancePredictor()
        model_info = predictor.get_model_info()
        feature_importance = predictor.get_feature_importance()
        
        return render(request, 'ml_system/model_info.html', {
            'model_info': model_info,
            'feature_importance': feature_importance
        })
    except Exception as e:
        messages.error(request, f"Error loading model information: {str(e)}")
        return render(request, 'ml_system/model_info.html', {
            'error': str(e)
        })


@csrf_exempt
@require_http_methods(["POST"])
def api_predict(request):
    """API endpoint for predictions"""
    try:
        data = json.loads(request.body)
        predictor = DjangoStudentPerformancePredictor()
        
        prediction = predictor.predict_single(
            hours_studied=data.get('hours_studied'),
            previous_scores=data.get('previous_scores'),
            extracurricular_activities=data.get('extracurricular_activities'),
            sleep_hours=data.get('sleep_hours'),
            sample_question_papers_practiced=data.get('sample_question_papers_practiced')
        )
        
        category, category_class = DjangoStudentPerformancePredictor.get_performance_category(prediction)
        
        return JsonResponse({
            'success': True,
            'predicted_score': round(prediction, 1),
            'category': category,
            'category_class': category_class
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })