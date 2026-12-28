

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils import timezone
from django.utils.html import format_html
from django.db import transaction

from .models import CustomUser, ShelterProfile
from .forms import ShelterVerificationForm


# Custom User Administration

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

    list_per_page = 20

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


# Shelter Profile Administration

@admin.register(ShelterProfile)
class ShelterProfileAdmin(admin.ModelAdmin):

    form = ShelterVerificationForm

    list_display = (
        'shelter_name',
        'user',
        'city',
        'state',
        'verification_badge',
        'created_at',
        'verified_by',
        'verified_at',
    )

    list_display_links = (
        'shelter_name',
    )

    list_filter = (
        'verification_status',
        'city',
        'state',
        'created_at',
        'verified_at',
    )

    search_fields = (
        'shelter_name',
        'registration_number',
        'user__username',
        'email',
        'city',
        'state',
    )

    ordering = ('-created_at',)

    list_per_page = 20

    list_select_related = (
        'user',
        'verified_by',
    )

    date_hierarchy = 'created_at'

    readonly_fields = (
        'user',
        'verified_by',
        'verified_at',
        'created_at',
        'updated_at',
        'logo_preview',
    )

    fieldsets = (

        (
            'Account Information',
            {
                'fields': (
                    'user',
                )
            }
        ),

        (
            'Organization Information',
            {
                'fields': (
                    'shelter_name',
                    'registration_number',
                    'description',
                )
            }
        ),

        (
            'Contact Information',
            {
                'fields': (
                    'email',
                    'phone',
                    'website',
                )
            }
        ),

        (
            'Location Information',
            {
                'fields': (
                    'address',
                    'city',
                    'state',
                    'postal_code',
                )
            }
        ),

        (
            'Shelter Branding',
            {
                'fields': (
                    'logo',
                    'logo_preview',
                )
            }
        ),

        (
            'Verification Information',
            {
                'fields': (
                    'verification_status',
                    'rejection_reason',
                    'verified_by',
                    'verified_at',
                )
            }
        ),

        (
            'Record Information',
            {
                'fields': (
                    'created_at',
                    'updated_at',
                ),
                'classes': ('collapse',),
            }
        ),

    )


    # Only existing applications can be reviewed.

    def has_add_permission(self, request):

        return False


    # Restrict verification changes to superusers.

    def has_change_permission(self, request, obj=None):

        return (
            request.user.is_active
            and request.user.is_superuser
        )


    # Prevent accidental deletion of applications.

    def has_delete_permission(self, request, obj=None):

        return False


    # Display verification status with colours.

    @admin.display(
        description='Verification Status',
        ordering='verification_status'
    )
    def verification_badge(self, obj):

        colours = {
            'pending': '#d97706',
            'approved': '#198754',
            'rejected': '#dc2626',
        }

        colour = colours.get(
            obj.verification_status,
            '#6c757d'
        )

        return format_html(
            '<span style="background:{};'
            'color:white;'
            'padding:5px 10px;'
            'border-radius:6px;'
            'font-weight:600;">{}</span>',
            colour,
            obj.get_verification_status_display()
        )


    # Display shelter logo.

    @admin.display(description='Logo Preview')
    def logo_preview(self, obj):

        if obj.logo:

            return format_html(
                '<img src="{}" '
                'style="max-width:150px;'
                'max-height:150px;'
                'object-fit:contain;'
                'border-radius:8px;" '
                'alt="Shelter logo">',
                obj.logo.url
            )

        return 'No logo uploaded'


    # Handle verification status changes.

    def save_model(self, request, obj, form, change):

        with transaction.atomic():

            previous_status = (
                ShelterProfile.objects
                .select_for_update()
                .values_list(
                    'verification_status',
                    flat=True
                )
                .get(pk=obj.pk)
            )

            status_changed = (
                previous_status != obj.verification_status
            )

            if obj.verification_status == (
                ShelterProfile.VerificationStatus.APPROVED
            ):

                obj.rejection_reason = ''

                if status_changed:

                    obj.verified_by = request.user
                    obj.verified_at = timezone.now()

            elif obj.verification_status == (
                ShelterProfile.VerificationStatus.REJECTED
            ):

                if status_changed:

                    obj.verified_by = request.user
                    obj.verified_at = None

            else:

                obj.rejection_reason = ''
                obj.verified_by = None
                obj.verified_at = None

            super().save_model(
                request,
                obj,
                form,
                change
            )

            # Synchronize shelter publishing permissions.

            CustomUser.objects.filter(
                pk=obj.user_id
            ).update(

                is_shelter=(
                    obj.verification_status ==
                    ShelterProfile.VerificationStatus.APPROVED
                )

            )
