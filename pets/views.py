
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from .models import Pet
from .forms import PetForm


def pet_list(request):
    pets = Pet.objects.filter(
        available=True
    ).order_by('-created_at', '-id')

    return render(
        request,
        'pets/pet_list.html',
        {'pets': pets}
    )


def pet_detail(request, pet_id):
    pet = get_object_or_404(
        Pet.objects.select_related('shelter'), 
        id=pet_id)

    return render(
        request,
        'pets/pet_detail.html',
        {'pet': pet}
    )


@login_required
def add_pet(request):

    if not request.user.is_shelter:
        raise PermissionDenied(
            "Only shelter accounts can add pets."
        )

    if request.method == 'POST':
        form = PetForm(request.POST, request.FILES)

        if form.is_valid():
            pet = form.save(commit=False)
            pet.shelter = request.user
            pet.available = True
            pet.save()

            return redirect('pet_list')

    else:
        form = PetForm()

    return render(
        request,
        'pets/add_pet.html',
        {'form': form}
    )
