from django import forms
from .models import CalculationJob

class UploadForm(forms.ModelForm):
    class Meta:
        model = CalculationJob
        fields = ['input_file']
