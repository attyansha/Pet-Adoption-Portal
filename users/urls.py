
from django.urls import path
from django.contrib.auth import views as auth_views

from .views import (
    register,
    shelter_register,
    shelter_status,
    public_shelter_profile,
)


urlpatterns = [

    path(
        'register/',
        register,
        name='register'
    ),

    path(
        'shelter/register/',
        shelter_register,
        name='shelter_register'
    ),

    path(
        'shelter/status/',
        shelter_status,
        name='shelter_status'
    ),

    path(
        'shelter/<int:shelter_id>/',
        public_shelter_profile,
        name='public_shelter_profile'
    ),

    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='users/login.html'
        ),
        name='login'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),

]
