from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProfileForm, RegisterForm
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
