from django import forms
from .models import Pet


class PetForm(forms.ModelForm):
    class Meta:
        model = Pet

        fields = [
            'name',
            'species',
            'breed',
            'age',
            'description',
            'image',
        ]

        widgets = {
            'name': forms.TextInput(
                attrs={'class': 'form-control'}
            ),
            'species': forms.Select(
                attrs={'class': 'form-select'}
            ),
            'breed': forms.TextInput(
                attrs={'class': 'form-control'}
            ),
            'age': forms.NumberInput(
                attrs={'class': 'form-control', 'min': 0}
            ),
            'description': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 4}
            ),
            'image': forms.ClearableFileInput(
                attrs={'class': 'form-control'}
            ),
        }