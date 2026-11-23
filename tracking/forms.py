from django import forms
from .models import WaterLog, SleepLog, ActivityLog


class WaterLogForm(forms.ModelForm):
    class Meta:
        model = WaterLog
        fields = ['amount_ml', 'date', 'time', 'notes']
        widgets = {
            'amount_ml': forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'placeholder': 'e.g. 250'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'notes': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Optional note'}),
        }


class SleepLogForm(forms.ModelForm):
    class Meta:
        model = SleepLog
        fields = ['sleep_time', 'wake_time', 'notes']
        widgets = {
            'sleep_time': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'wake_time': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }


class ActivityLogForm(forms.ModelForm):
    class Meta:
        model = ActivityLog
        fields = ['date', 'steps', 'walking_minutes', 'running_minutes', 'cycling_minutes',
                  'other_activity', 'other_duration_minutes', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'steps': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'walking_minutes': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'running_minutes': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'cycling_minutes': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'other_activity': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Swimming'}),
            'other_duration_minutes': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }
