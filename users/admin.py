
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):

    list_display = (
        'username',
        'email',
        'first_name',
        'last_name',
        'is_shelter',
        'is_adopter',
        'is_active',
        'is_staff',
    )

    search_fields = (
        'username',
        'email',
        'first_name',
        'last_name',
    )

    list_filter = (
        'is_shelter',
        'is_adopter',
        'is_active',
        'is_staff',
        'is_superuser',
    )

    ordering = ('username',)

    fieldsets = UserAdmin.fieldsets + (
        (
            'User Roles',
            {
                'fields': (
                    'is_shelter',
                    'is_adopter',
                )
            }
        ),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            'User Roles',
            {
                'fields': (
                    'email',
                    'is_shelter',
                    'is_adopter',
                )
            }
        ),
    )

    list_per_page = 20
