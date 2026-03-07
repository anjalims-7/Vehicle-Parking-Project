from django import forms

from .models import Vehicle,Feedback

class VehicleForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        fields = ['vehicle_number', 'vehicle_type', 'model', 'color']

class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.NumberInput(attrs={'min': 1, 'max': 5, 'placeholder': '1-5'}),
            'comment': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Write your feedback here...'}),
        }