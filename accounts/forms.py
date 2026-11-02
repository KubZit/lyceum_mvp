from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import User


class RegisterForm(UserCreationForm):
    """Sign-up form.

    UserCreationForm runs the AUTH_PASSWORD_VALIDATORS for us, so password
    strength rules live in one place (settings.py).
    """

    class Meta:
        model = User
        fields = ["email", "first_name", "last_name"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Give every field a Bootstrap class without writing it in templates.
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class EmailLoginForm(AuthenticationForm):
    """Login form. AuthenticationForm's field is called `username`; we just
    relabel it to e-mail (our USERNAME_FIELD is the e-mail)."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "E-mail"
        self.fields["username"].widget = forms.EmailInput(
            attrs={"class": "form-control", "autofocus": True}
        )
        self.fields["password"].widget.attrs.setdefault("class", "form-control")


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
