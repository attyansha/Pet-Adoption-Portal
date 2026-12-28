
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def verified_shelter_required(view_func):

    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        if not request.user.can_manage_pets:

            raise PermissionDenied(
                "Only verified shelters and administrators "
                "can manage pet listings."
            )

        return view_func(request, *args, **kwargs)

    return wrapper
