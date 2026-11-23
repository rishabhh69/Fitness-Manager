from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import UserProfile


class UserRegistrationForm(UserCreationForm):
    """Registration form extending Django's UserCreationForm."""
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('A user with this email already exists.')
        return email


class UserProfileForm(forms.ModelForm):
    """Form for editing user profile details."""

    class Meta:
        model = UserProfile
        fields = [
            'full_name', 'age', 'gender', 'height_cm', 'weight_kg',
            'fitness_goal', 'fitness_experience', 'dietary_preference',
            'daily_workout_minutes', 'monthly_food_budget',
            'workout_location', 'available_equipment',
            'preferred_sleep_hours', 'daily_water_target_ml',
        ]
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your full name'}),
            'age': forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'max': '120'}),
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'height_cm': forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'step': '0.1', 'placeholder': 'e.g. 170.5'}),
            'weight_kg': forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'step': '0.1', 'placeholder': 'e.g. 65.0'}),
            'fitness_goal': forms.Select(attrs={'class': 'form-select'}),
            'fitness_experience': forms.Select(attrs={'class': 'form-select'}),
            'dietary_preference': forms.Select(attrs={'class': 'form-select'}),
            'daily_workout_minutes': forms.NumberInput(attrs={'class': 'form-control', 'min': '5', 'max': '300'}),
            'monthly_food_budget': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '100'}),
            'workout_location': forms.Select(attrs={'class': 'form-select'}),
            'available_equipment': forms.Textarea(attrs={'class': 'form-control', 'rows': 2,
                                                          'placeholder': 'e.g. dumbbells, resistance band, yoga mat'}),
            'preferred_sleep_hours': forms.NumberInput(attrs={'class': 'form-control', 'min': '4', 'max': '12', 'step': '0.5'}),
            'daily_water_target_ml': forms.NumberInput(attrs={'class': 'form-control', 'min': '500', 'step': '100'}),
        }

    def clean_height_cm(self):
        value = self.cleaned_data.get('height_cm')
        if value is not None and value <= 0:
            raise forms.ValidationError('Height must be a positive number.')
        return value

    def clean_weight_kg(self):
        value = self.cleaned_data.get('weight_kg')
        if value is not None and value <= 0:
            raise forms.ValidationError('Weight must be a positive number.')
        return value

    def clean_monthly_food_budget(self):
        value = self.cleaned_data.get('monthly_food_budget')
        if value is not None and value < 0:
            raise forms.ValidationError('Budget cannot be negative.')
        return value
