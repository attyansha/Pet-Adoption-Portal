from django.db import models
from django.conf import settings


class Pet(models.Model):

    SPECIES_CHOICES = [
        ('Dog', 'Dog'),
        ('Cat', 'Cat'),
        ('Other', 'Other'),
    ]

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

    age = models.PositiveIntegerField()

    description = models.TextField()

    image = models.ImageField(
        upload_to='pet_images/'
    )

    available = models.BooleanField(default=True)

    shelter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='shelter_pets'
    )

    def __str__(self):
        return self.name