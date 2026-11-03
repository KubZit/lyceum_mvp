from django import forms
from django.contrib.auth import password_validation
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


class AdminUserCreateForm(forms.ModelForm):
    """Admin-only: create an account for someone else (e.g. a student).

    The password may be left blank, in which case the view generates one and
    shows it to the admin once, to hand over to the student.
    """

    password = forms.CharField(
        label="Počáteční heslo",
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control"}),
        help_text="Nechte prázdné pro automatické vygenerování.",
    )

    class Meta:
        model = User
        fields = ["email", "first_name", "last_name", "role"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            css = "form-select" if name == "role" else "form-control"
            field.widget.attrs.setdefault("class", css)

    def clean_password(self):
        pw = self.cleaned_data.get("password")
        if pw:
            # Only validate a password the admin typed; generated ones are
            # already strong (see the view).
            password_validation.validate_password(pw)
        return pw


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
