from django import forms
from .models import WorkoutLog


class WorkoutLogForm(forms.ModelForm):
    """Form for logging a workout."""

    class Meta:
        model = WorkoutLog
        fields = ['exercise', 'date', 'duration_minutes', 'sets', 'repetitions', 'notes', 'completed']
        widgets = {
            'exercise': forms.Select(attrs={'class': 'form-select'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'duration_minutes': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'sets': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'repetitions': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'completed': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean_duration_minutes(self):
        value = self.cleaned_data.get('duration_minutes')
        if value is not None and value <= 0:
            raise forms.ValidationError('Duration must be at least 1 minute.')
        return value
