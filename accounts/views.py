from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.crypto import get_random_string

from .forms import AdminUserCreateForm, ProfileForm, RegisterForm
from .models import User


def register(request):
    if request.user.is_authenticated:
        return redirect("book_list")
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # log the new user straight in
            messages.success(request, "Účet byl vytvořen. Vítejte!")
            return redirect("book_list")
    else:
        form = RegisterForm()
    return render(request, "registration/register.html", {"form": form})


@login_required
def profile(request):
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil byl uložen.")
            return redirect("profile")
    else:
        form = ProfileForm(instance=request.user)
    return render(request, "accounts/profile.html", {"form": form})


@login_required
def user_list(request):
    """List of users as cards.

    Admins see everyone (including soft-deleted accounts, with a Restore
    button). Normal users see only live accounts.
    """
    if request.user.is_admin:
        users = User.objects.all()
    else:
        users = User.objects.active()
    return render(request, "accounts/user_list.html", {"users": users})


def _require_admin(request):
    # Server-side authorization. Hiding the button in the template is NOT
    # enough - anyone can POST to this URL directly.
    if not request.user.is_admin:
        raise PermissionDenied("Tato akce je jen pro administrátory.")


@login_required
def user_delete(request, pk):
    if request.method != "POST":
        raise PermissionDenied("Použijte tlačítko (POST).")
    _require_admin(request)
    user = get_object_or_404(User, pk=pk)
    if user == request.user:
        messages.warning(request, "Nemůžete smazat sami sebe.")
    else:
        user.soft_delete()
        messages.success(request, f"Uživatel {user.email} byl smazán (lze obnovit).")
    return redirect("user_list")


@login_required
def user_restore(request, pk):
    if request.method != "POST":
        raise PermissionDenied("Použijte tlačítko (POST).")
    _require_admin(request)
    user = get_object_or_404(User, pk=pk)
    user.restore()
    messages.success(request, f"Uživatel {user.email} byl obnoven.")
    return redirect("user_list")


@login_required
def user_create(request):
    """Admin-only: create an account for a student (or another admin)."""
    _require_admin(request)  # blocks non-admins on GET and POST
    if request.method == "POST":
        form = AdminUserCreateForm(request.POST)
        if form.is_valid():
            typed = form.cleaned_data.get("password")
            password = typed or get_random_string(12)
            user = User.objects.create_user(
                email=form.cleaned_data["email"],
                password=password,
                first_name=form.cleaned_data["first_name"],
                last_name=form.cleaned_data["last_name"],
                role=form.cleaned_data["role"],
            )
            if typed:
                messages.success(request, f"Účet {user.email} byl vytvořen.")
            else:
                # Shown once so the admin can hand the password to the student.
                messages.success(
                    request,
                    f"Účet {user.email} vytvořen. Vygenerované heslo: {password}",
                )
            return redirect("user_list")
    else:
        form = AdminUserCreateForm()
    return render(request, "accounts/user_form.html",
                  {"form": form, "title": "Nový uživatel"})
