from django import forms
from .models import MealLog


class MealLogForm(forms.ModelForm):
    class Meta:
        model = MealLog
        fields = ['food_item', 'meal_type', 'servings', 'date', 'notes']
        widgets = {
            'food_item': forms.Select(attrs={'class': 'form-select'}),
            'meal_type': forms.Select(attrs={'class': 'form-select'}),
            'servings': forms.NumberInput(attrs={'class': 'form-control', 'min': '0.5', 'step': '0.5'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

    def clean_servings(self):
        value = self.cleaned_data.get('servings')
        if value is not None and value <= 0:
            raise forms.ValidationError('Servings must be greater than 0.')
        return value
