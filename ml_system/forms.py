from django import forms
from .models import StudentPerformance


class StudentPredictionForm(forms.Form):
    """Form for student performance prediction"""
    
    hours_studied = forms.IntegerField(
        min_value=0, max_value=24, required=False,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '6',
            'min': '0',
            'max': '24'
        }),
        help_text='Hours studied per week (leave empty for default: 6)',
        label='Hours Studied per Week'
    )
    
    previous_scores = forms.IntegerField(
        min_value=0, max_value=100, required=False,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '75',
            'min': '0',
            'max': '100'
        }),
        help_text='Previous academic scores 0-100 (leave empty for default: 75)',
        label='Previous Scores'
    )
    
    extracurricular_activities = forms.ChoiceField(
        choices=[
            ('', 'Default (Yes)'),
            ('True', 'Yes'),
            ('False', 'No')
        ],
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
        help_text='Participation in extracurricular activities',
        label='Extracurricular Activities'
    )
    
    sleep_hours = forms.IntegerField(
        min_value=1, max_value=24, required=False,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '7',
            'min': '1',
            'max': '24'
        }),
        help_text='Hours of sleep per night (leave empty for default: 7)',
        label='Sleep Hours per Night'
    )
    
    sample_question_papers_practiced = forms.IntegerField(
        min_value=0, max_value=20, required=False,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '4',
            'min': '0',
            'max': '20'
        }),
        help_text='Number of practice papers completed (leave empty for default: 4)',
        label='Practice Papers Completed'
    )
    
    def clean_extracurricular_activities(self):
        """Convert string to boolean"""
        value = self.cleaned_data.get('extracurricular_activities')
        if value == '':
            return None
        return value == 'True'


class StudentPerformanceForm(forms.ModelForm):
    """Form for adding actual student performance data"""
    
    class Meta:
        model = StudentPerformance
        fields = [
            'hours_studied', 'previous_scores', 'extracurricular_activities',
            'sleep_hours', 'sample_question_papers_practiced', 'performance_index'
        ]
        widgets = {
            'hours_studied': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'max': '24'}),
            'previous_scores': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'max': '100'}),
            'extracurricular_activities': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'sleep_hours': forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'max': '24'}),
            'sample_question_papers_practiced': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'max': '20'}),
            'performance_index': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'max': '100'}),
        }


class BatchPredictionForm(forms.Form):
    """Form for batch predictions via CSV upload"""
    
    csv_file = forms.FileField(
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': '.csv'
        }),
        help_text='Upload a CSV file with columns: hours_studied, previous_scores, extracurricular_activities, sleep_hours, sample_question_papers_practiced',
        label='CSV File'
    )