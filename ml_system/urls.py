from django.urls import path
from . import views

app_name = 'ml_system'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('predict/', views.predict_view, name='predict'),
    path('batch-predict/', views.batch_predict_view, name='batch_predict'),
    path('history/', views.history_view, name='history'),
    path('add-data/', views.add_data_view, name='add_data'),
    path('data/', views.data_view, name='data'),
    path('model-info/', views.model_info_view, name='model_info'),
    path('api/predict/', views.api_predict, name='api_predict'),
]