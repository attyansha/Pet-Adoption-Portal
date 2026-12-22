
from django.db import models
from django.conf import settings


class Pet(models.Model):

    # Choice fields

    SPECIES_CHOICES = [
        ('Dog', 'Dog'),
        ('Cat', 'Cat'),
        ('Rabbit', 'Rabbit'),
        ('Bird', 'Bird'),
        ('Other', 'Other'),
    ]

    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Unknown', 'Unknown'),
    ]

    SIZE_CHOICES = [
        ('Small', 'Small'),
        ('Medium', 'Medium'),
        ('Large', 'Large'),
        ('Unknown', 'Unknown'),
    ]

    ENERGY_CHOICES = [
        ('Low', 'Low'),
        ('Moderate', 'Moderate'),
        ('High', 'High'),
        ('Unknown', 'Unknown'),
    ]

    HEALTH_CHOICES = [
        ('Healthy', 'Healthy'),
        ('Under Treatment', 'Under Treatment'),
        ('Special Needs', 'Special Needs'),
        ('Unknown', 'Unknown'),
    ]

    # Basic information

    name = models.CharField(max_length=100)

    species = models.CharField(
        max_length=50,
        choices=SPECIES_CHOICES
    )

    breed = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    age = models.PositiveIntegerField(
        help_text="Age in completed years"
    )

    gender = models.CharField(
        max_length=20,
        choices=GENDER_CHOICES,
        default='Unknown'
    )

    size = models.CharField(
        max_length=20,
        choices=SIZE_CHOICES,
        default='Unknown'
    )

    color = models.CharField(
        max_length=100,
        blank=True,
        default=''
    )

    description = models.TextField()

    image = models.ImageField(
        upload_to='pet_images/'
    )

    # Location information

    location = models.CharField(
        max_length=150,
        blank=True,
        default=''
    )

    # Medical information

    vaccinated = models.BooleanField(
        null=True,
        blank=True,
        default=None
    )

    neutered = models.BooleanField(
        null=True,
        blank=True,
        default=None
    )

    health_status = models.CharField(
        max_length=30,
        choices=HEALTH_CHOICES,
        default='Unknown'
    )

    special_needs = models.TextField(
        blank=True,
        default=''
    )

    # Behaviour and compatibility

    energy_level = models.CharField(
        max_length=20,
        choices=ENERGY_CHOICES,
        default='Unknown'
    )

    temperament = models.TextField(
        blank=True,
        default=''
    )

    good_with_children = models.BooleanField(
        null=True,
        blank=True,
        default=None
    )

    good_with_dogs = models.BooleanField(
        null=True,
        blank=True,
        default=None
    )

    good_with_cats = models.BooleanField(
        null=True,
        blank=True,
        default=None
    )

    house_trained = models.BooleanField(
        null=True,
        blank=True,
        default=None
    )

    # Adoption information

    available = models.BooleanField(default=True)

    shelter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='shelter_pets'
    )

    # Timestamps

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ['-created_at']

        indexes = [
            models.Index(fields=['species']),
            models.Index(fields=['available']),
            models.Index(fields=['location']),
        ]

    def __str__(self):
        return self.name
