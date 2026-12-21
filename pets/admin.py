from django.contrib import admin
from .models import Pet


@admin.register(Pet)
class PetAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'species',
        'breed',
        'age',
        'available',
        'shelter',
    )

    search_fields = (
        'name',
        'breed',
        'species',
        'shelter__username',
    )

    list_filter = (
        'available',
        'species',
        'breed',
    )

    ordering = ('name',)

    list_per_page = 20