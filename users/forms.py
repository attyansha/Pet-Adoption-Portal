
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.validators import RegexValidator

from .models import CustomUser, ShelterProfile


# Adopter Registration Form

class CustomUserCreationForm(UserCreationForm):

    email = forms.EmailField(required=True)

    class Meta:
        model = CustomUser

        fields = [
            'username',
            'email',
            'password1',
            'password2',
        ]

    def save(self, commit=True):
        user = super().save(commit=False)

        user.is_adopter = True
        user.is_shelter = False

        if commit:
            user.save()

        return user


# Shelter Account Registration Form

class ShelterAccountForm(UserCreationForm):

    email = forms.EmailField(
        required=True,
        label='Account Email'
    )

    class Meta:

        model = CustomUser

        fields = [
            'username',
            'email',
            'password1',
            'password2',
        ]

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        placeholders = {
            'username': 'Choose a username',
            'email': 'Enter your account email',
            'password1': 'Create a password',
            'password2': 'Confirm your password',
        }

        for field_name, field in self.fields.items():

            field.widget.attrs.update({
                'class': 'form-control',
                'placeholder': placeholders.get(
                    field_name, ''
                ),
            })

    def clean_email(self):

        email = self.cleaned_data['email'].strip().lower()

        if CustomUser.objects.filter(
            email__iexact=email
        ).exists():

            raise forms.ValidationError(
                'An account with this email already exists.'
            )

        return email

    def save(self, commit=True):

        user = super().save(commit=False)

        # Shelter applicants cannot publish pets
        # until their application is approved.

        user.is_shelter = False
        user.is_adopter = False

        if commit:
            user.save()

        return user


# Shelter Organization Registration Form

class ShelterProfileForm(forms.ModelForm):

    phone = forms.CharField(
        max_length=20,
        validators=[
            RegexValidator(
                regex=r'^\+?[0-9][0-9\s\-()]{6,19}$',
                message='Enter a valid phone number.'
            )
        ]
    )

    postal_code = forms.CharField(
        max_length=15,
        validators=[
            RegexValidator(
                regex=r'^[A-Za-z0-9][A-Za-z0-9\s-]{1,14}$',
                message='Enter a valid postal code.'
            )
        ]
    )

    class Meta:

        model = ShelterProfile

        fields = [
            'shelter_name',
            'registration_number',
            'description',
            'email',
            'phone',
            'website',
            'address',
            'city',
            'state',
            'postal_code',
            'logo',
        ]

        labels = {
            'shelter_name': 'Shelter Name',
            'registration_number': 'Registration Number',
            'description': 'About Your Shelter',
            'email': 'Organization Email',
            'phone': 'Contact Number',
            'website': 'Official Website',
            'address': 'Shelter Address',
            'city': 'City',
            'state': 'State',
            'postal_code': 'Postal Code',
            'logo': 'Shelter Logo',
        }

        widgets = {

            'shelter_name': forms.TextInput(attrs={
                'placeholder': 'Enter organization name'
            }),

            'registration_number': forms.TextInput(attrs={
                'placeholder': 'Registration number (optional)'
            }),

            'description': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Describe your shelter and its mission'
            }),

            'email': forms.EmailInput(attrs={
                'placeholder': 'Enter organization email'
            }),

            'website': forms.URLInput(attrs={
                'placeholder': 'https://example.org'
            }),

            'address': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Enter shelter address'
            }),

            'city': forms.TextInput(attrs={
                'placeholder': 'Enter city'
            }),

            'state': forms.TextInput(attrs={
                'placeholder': 'Enter state'
            }),

            'logo': forms.ClearableFileInput(attrs={
                'accept': 'image/jpeg,image/png,image/webp'
            }),

        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        for field in self.fields.values():

            field.widget.attrs['class'] = 'form-control'

        self.fields['phone'].widget.attrs.update({
            'placeholder': 'Enter contact number',
            'type': 'tel',
        })

        self.fields['postal_code'].widget.attrs.update({
            'placeholder': 'Enter postal code'
        })

        self.fields['registration_number'].help_text = (
            'Provide an official registration number if applicable.'
        )

        self.fields['logo'].help_text = (
            'Accepted formats: JPG, PNG and WEBP. Maximum size: 2 MB.'
        )

    def clean_shelter_name(self):

        shelter_name = self.cleaned_data['shelter_name'].strip()

        if len(shelter_name) < 3:

            raise forms.ValidationError(
                'Shelter name must contain at least 3 characters.'
            )

        return shelter_name

    def clean_description(self):

        description = self.cleaned_data['description'].strip()

        if len(description) < 20:

            raise forms.ValidationError(
                'Please provide a description of at least 20 characters.'
            )

        return description

    def clean_email(self):

        return self.cleaned_data['email'].strip().lower()

    def clean_phone(self):

        phone = self.cleaned_data['phone'].strip()

        digit_count = sum(
            char.isdigit() for char in phone
        )

        if digit_count < 7 or digit_count > 15:

            raise forms.ValidationError(
                'Phone number must contain between 7 and 15 digits.'
            )

        return phone

    def clean_logo(self):

        logo = self.cleaned_data.get('logo')

        if logo:

            maximum_size = 2 * 1024 * 1024

            if logo.size > maximum_size:

                raise forms.ValidationError(
                    'Shelter logo must not exceed 2 MB.'
                )

            image = getattr(logo, 'image', None)

            if image is None or image.format not in {
                'JPEG', 'PNG', 'WEBP'
            }:

                raise forms.ValidationError(
                    'Only JPG, PNG and WEBP images are allowed.'
                )

        return logo


# Administrator Shelter Verification Form

class ShelterVerificationForm(forms.ModelForm):

    class Meta:

        model = ShelterProfile
        fields = '__all__'

    def clean(self):

        cleaned_data = super().clean()

        status = cleaned_data.get(
            'verification_status'
        )

        rejection_reason = (
            cleaned_data.get('rejection_reason') or ''
        ).strip()

        if status == ShelterProfile.VerificationStatus.REJECTED:

            if not rejection_reason:

                self.add_error(
                    'rejection_reason',
                    'A rejection reason is required when rejecting a shelter.'
                )

            elif len(rejection_reason) < 10:

                self.add_error(
                    'rejection_reason',
                    'Please provide a rejection reason of at least 10 characters.'
                )

        elif status in (
            ShelterProfile.VerificationStatus.APPROVED,
            ShelterProfile.VerificationStatus.PENDING,
        ):

            cleaned_data['rejection_reason'] = ''

        return cleaned_data
