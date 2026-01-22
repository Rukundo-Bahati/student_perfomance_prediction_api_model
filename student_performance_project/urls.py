"""
URL configuration for student_performance_project project.
"""
from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', lambda request: redirect('ml_system:home')),
    path('ml/', include('ml_system.urls')),
]