
from django import forms
from .models import Pet


class PetForm(forms.ModelForm):

    class Meta:
        model = Pet

        fields = [
            # Basic information
            'name',
            'species',
            'breed',
            'age',
            'gender',
            'size',
            'color',
            'description',
            'image',

            # Location information
            'location',

            # Medical information
            'vaccinated',
            'neutered',
            'health_status',
            'special_needs',

            # Behaviour and temperament
            'energy_level',
            'temperament',
            'house_trained',

            # Compatibility information
            'good_with_children',
            'good_with_dogs',
            'good_with_cats',
        ]

        widgets = {
            'age': forms.NumberInput(attrs={
                'min': 0,
                'placeholder': 'Age in years'
            }),

            'name': forms.TextInput(attrs={
                'placeholder': 'Enter pet name'
            }),

            'breed': forms.TextInput(attrs={
                'placeholder': 'Enter breed'
            }),

            'color': forms.TextInput(attrs={
                'placeholder': 'Enter pet colour'
            }),

            'location': forms.TextInput(attrs={
                'placeholder': 'City, State'
            }),

            'description': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Tell adopters about this pet'
            }),

            'temperament': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Describe the personality of the pet'
            }),

            'special_needs': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Mention any additional care requirements'
            }),
        }

        labels = {
            'age': 'Age (in years)',
            'color': 'Colour',
            'neutered': 'Spayed / Neutered',
            'house_trained': 'House trained',
            'good_with_children': 'Good with children',
            'good_with_dogs': 'Good with dogs',
            'good_with_cats': 'Good with cats',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = 'form-control'

        nullable_boolean_fields = [
            'vaccinated',
            'neutered',
            'house_trained',
            'good_with_children',
            'good_with_dogs',
            'good_with_cats',
        ]

        for field_name in nullable_boolean_fields:
            self.fields[field_name].widget.choices = [
                ('unknown', 'Unknown'),
                ('true', 'Yes'),
                ('false', 'No'),
            ]
