
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.db import models


class CustomUser(AbstractUser):

    is_shelter = models.BooleanField(default=False)
    is_adopter = models.BooleanField(default=True)

    @property
    def is_verified_shelter(self):

        if not self.is_active or not self.is_shelter:
            return False

        profile = getattr(
            self,
            'shelter_profile',
            None
        )

        return (
            profile is not None
            and profile.is_verified
        )

    @property
    def can_manage_pets(self):

        if not self.is_active:
            return False

        if self.is_superuser:
            return True

        return self.is_verified_shelter

class ShelterProfile(models.Model):

    class VerificationStatus(models.TextChoices):
        PENDING = 'pending', 'Pending'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'

    # Associated user account

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='shelter_profile'
    )

    # Organization information

    shelter_name = models.CharField(
        max_length=200
    )

    registration_number = models.CharField(
        max_length=100,
        blank=True,
        default=''
    )

    description = models.TextField()

    # Contact information

    email = models.EmailField()

    phone = models.CharField(
        max_length=20
    )

    website = models.URLField(
        blank=True,
        default=''
    )

    # Location information

    address = models.TextField()

    city = models.CharField(
        max_length=100
    )

    state = models.CharField(
        max_length=100
    )

    postal_code = models.CharField(
        max_length=15
    )

    # Shelter branding

    logo = models.ImageField(
        upload_to='shelter_logos/',
        blank=True,
        null=True
    )

    # Verification information

    verification_status = models.CharField(
        max_length=20,
        choices=VerificationStatus.choices,
        default=VerificationStatus.PENDING
    )

    rejection_reason = models.TextField(
        blank=True,
        default=''
    )

    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_shelters'
    )

    verified_at = models.DateTimeField(
        null=True,
        blank=True
    )

    # Record information

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    @property
    def is_verified(self):
        return (
            self.verification_status ==
            self.VerificationStatus.APPROVED
        )

    class Meta:

        ordering = ['-created_at']

        indexes = [
            models.Index(fields=['verification_status']),
            models.Index(fields=['city']),
            models.Index(fields=['state']),
        ]

        verbose_name = 'Shelter Profile'
        verbose_name_plural = 'Shelter Profiles'

    def __str__(self):
        return self.shelter_name
