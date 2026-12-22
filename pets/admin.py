
from django.contrib import admin
from .models import Pet


@admin.register(Pet)
class PetAdmin(admin.ModelAdmin):

    # Columns displayed in the pet list
    list_display = (
        'name',
        'species',
        'breed',
        'age',
        'gender',
        'size',
        'location',
        'vaccinated',
        'available',
        'shelter',
        'created_at',
    )

    # Sidebar filters
    list_filter = (
        'available',
        'species',
        'gender',
        'size',
        'health_status',
        'vaccinated',
        'neutered',
        'energy_level',
        'good_with_children',
        'good_with_dogs',
        'good_with_cats',
        'house_trained',
        'created_at',
    )

    # Search functionality
    search_fields = (
        'name',
        'species',
        'breed',
        'location',
        'color',
        'description',
        'shelter__username',
    )

    # Default ordering
    ordering = ('-created_at',)

    # Pagination
    list_per_page = 20

    # Read-only fields
    readonly_fields = (
        'created_at',
        'updated_at',
    )

    # Editable fields directly from the list
    list_editable = ('available',)

    # Clickable columns
    list_display_links = ('name',)

    # Date-based navigation
    date_hierarchy = 'created_at'

    # Optimize shelter-related database queries
    list_select_related = ('shelter',)

    # Organized form sections
    fieldsets = (
        ('Basic Information', {
            'fields': (
                'name',
                'species',
                'breed',
                'age',
                'gender',
                'size',
                'color',
                'description',
                'image',
            )
        }),

        ('Location Information', {
            'fields': (
                'location',
            )
        }),

        ('Medical Information', {
            'fields': (
                'vaccinated',
                'neutered',
                'health_status',
                'special_needs',
            )
        }),

        ('Behaviour and Temperament', {
            'fields': (
                'energy_level',
                'temperament',
                'house_trained',
            )
        }),

        ('Compatibility Information', {
            'fields': (
                'good_with_children',
                'good_with_dogs',
                'good_with_cats',
            )
        }),

        ('Adoption Information', {
            'fields': (
                'available',
                'shelter',
            )
        }),

        ('Record Information', {
            'fields': (
                'created_at',
                'updated_at',
            ),
            'classes': ('collapse',),
        }),
    )
