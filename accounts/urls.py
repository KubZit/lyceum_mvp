from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .forms import EmailLoginForm

urlpatterns = [
    # Auth: login/logout use Django's built-in views with our form/templates.
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="registration/login.html",
            authentication_form=EmailLoginForm,
            redirect_authenticated_user=True,
        ),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("register/", views.register, name="register"),

    path("profil/", views.profile, name="profile"),
    path("uzivatele/", views.user_list, name="user_list"),
    path("uzivatele/novy/", views.user_create, name="user_create"),
    path("uzivatele/<int:pk>/smazat/", views.user_delete, name="user_delete"),
    path("uzivatele/<int:pk>/obnovit/", views.user_restore, name="user_restore"),
]
