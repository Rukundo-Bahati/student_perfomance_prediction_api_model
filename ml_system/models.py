from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class StudentPerformance(models.Model):
    """Model for storing student performance data"""
    hours_studied = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(24)],
        help_text="Hours spent studying per week"
    )
    previous_scores = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Previous academic scores (0-100)"
    )
    extracurricular_activities = models.BooleanField(
        help_text="Participation in extracurricular activities"
    )
    sleep_hours = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(24)],
        help_text="Hours of sleep per night"
    )
    sample_question_papers_practiced = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(20)],
        help_text="Number of practice papers completed"
    )
    performance_index = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Actual performance score"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'student_performance'
        verbose_name = 'Student Performance'
        verbose_name_plural = 'Student Performances'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Student Performance: {self.performance_index} (ID: {self.id})"


class PredictionHistory(models.Model):
    """Model for storing prediction history"""
    hours_studied = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(24)]
    )
    previous_scores = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    extracurricular_activities = models.BooleanField()
    sleep_hours = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(24)]
    )
    sample_question_papers_practiced = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(20)]
    )
    predicted_score = models.FloatField(
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    model_used = models.CharField(max_length=100, default='Unknown')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Prediction History'
        verbose_name_plural = 'Prediction Histories'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Prediction: {self.predicted_score:.1f} ({self.created_at.strftime('%Y-%m-%d %H:%M')})"
    
    @property
    def performance_category(self):
        """Get performance category based on predicted score"""
        if self.predicted_score >= 85:
            return "Excellent"
        elif self.predicted_score >= 75:
            return "Good"
        elif self.predicted_score >= 65:
            return "Average"
        elif self.predicted_score >= 50:
            return "Below Average"
        else:
            return "Needs Improvement"