from django.contrib import admin
from .models import StudentPerformance, PredictionHistory


@admin.register(StudentPerformance)
class StudentPerformanceAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'hours_studied', 'previous_scores', 'extracurricular_activities',
        'sleep_hours', 'sample_question_papers_practiced', 'performance_index', 'created_at'
    ]
    list_filter = ['extracurricular_activities', 'created_at']
    search_fields = ['id', 'performance_index']
    ordering = ['-created_at']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Study Information', {
            'fields': ('hours_studied', 'previous_scores', 'sample_question_papers_practiced')
        }),
        ('Personal Information', {
            'fields': ('extracurricular_activities', 'sleep_hours')
        }),
        ('Performance', {
            'fields': ('performance_index',)
        }),
        ('Metadata', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(PredictionHistory)
class PredictionHistoryAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'predicted_score', 'performance_category', 'hours_studied',
        'previous_scores', 'extracurricular_activities', 'model_used', 'created_at'
    ]
    list_filter = ['extracurricular_activities', 'model_used', 'created_at']
    search_fields = ['id', 'predicted_score']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'performance_category']
    
    fieldsets = (
        ('Input Data', {
            'fields': (
                'hours_studied', 'previous_scores', 'extracurricular_activities',
                'sleep_hours', 'sample_question_papers_practiced'
            )
        }),
        ('Prediction Results', {
            'fields': ('predicted_score', 'performance_category', 'model_used')
        }),
        ('Metadata', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def performance_category(self, obj):
        return obj.performance_category
    performance_category.short_description = 'Category'