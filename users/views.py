from django.shortcuts import get_object_or_404
from pets.models import Pet
from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction, IntegrityError

from .forms import (
    CustomUserCreationForm,
    ShelterAccountForm,
    ShelterProfileForm,
)

from .models import ShelterProfile


# Adopter Registration

def register(request):

    if request.user.is_authenticated:
        return redirect('pet_list')

    if request.method == 'POST':

        form = CustomUserCreationForm(request.POST)

        if form.is_valid():

            user = form.save()

            login(request, user)

            messages.success(
                request,
                'Your account has been created successfully!'
            )

            return redirect('pet_list')

    else:

        form = CustomUserCreationForm()

    return render(
        request,
        'users/register.html',
        {'form': form}
    )


# Shelter Registration

def shelter_register(request):

    # Existing shelter applicants should see their
    # application status instead of registering again.

    if request.user.is_authenticated:

        if ShelterProfile.objects.filter(
            user=request.user
        ).exists():

            return redirect('shelter_status')

        messages.info(
            request,
            'Please log out to register a separate shelter account.'
        )

        return redirect('pet_list')

    if request.method == 'POST':

        account_form = ShelterAccountForm(
            request.POST,
            prefix='account'
        )

        profile_form = ShelterProfileForm(
            request.POST,
            request.FILES,
            prefix='profile'
        )

        account_valid = account_form.is_valid()
        profile_valid = profile_form.is_valid()

        if account_valid and profile_valid:

            try:

                with transaction.atomic():

                    user = account_form.save()

                    profile = profile_form.save(
                        commit=False
                    )

                    profile.user = user

                    profile.verification_status = (
                        ShelterProfile.VerificationStatus.PENDING
                    )

                    profile.save()

            except IntegrityError:

                account_form.add_error(
                    None,
                    'Registration could not be completed. '
                    'Please check your details and try again.'
                )

            else:

                login(request, user)

                messages.success(
                    request,
                    'Your shelter application has been submitted '
                    'successfully and is awaiting verification.'
                )

                return redirect('shelter_status')

    else:

        account_form = ShelterAccountForm(
            prefix='account'
        )

        profile_form = ShelterProfileForm(
            prefix='profile'
        )

    return render(
        request,
        'users/shelter_register.html',
        {
            'account_form': account_form,
            'profile_form': profile_form,
        }
    )


# Shelter Application Status


@login_required
def shelter_status(request):

    profile = (
        ShelterProfile.objects
        .filter(user=request.user)
        .first()
    )

    if profile is None:

        messages.warning(
            request,
            'No shelter application was found for your account.'
        )

        return redirect('pet_list')

    return render(
        request,
        'users/shelter_status.html',
        {
            'profile': profile,
        }
    )


# Public Shelter Profile

def public_shelter_profile(request, shelter_id):

    profile = get_object_or_404(

        ShelterProfile.objects.select_related('user'),

        pk=shelter_id,

        verification_status=(
            ShelterProfile.VerificationStatus.APPROVED
        ),

        user__is_active=True,

        user__is_shelter=True

    )

    pets = (

        Pet.objects

        .filter(
            shelter=profile.user,
            available=True
        )

        .order_by('-created_at', '-id')

    )

    context = {

        'profile': profile,

        'pets': pets,

        'available_pet_count': pets.count(),

    }

    return render(

        request,

        'users/public_shelter_profile.html',

        context

    )
