from django import forms
from . import models

class UserForm(forms.ModelForm):
    class Meta:
        model=models.userdetails
        fields='__all__'


# forms.py

# forms.py
from django import forms
from .models import Feedback

class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['name', 'message']
