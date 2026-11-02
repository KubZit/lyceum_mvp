from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    """Minimal admin wired to our custom user model."""

    ordering = ["email"]
    list_display = ["email", "first_name", "last_name", "role", "last_seen_at", "deleted_at"]
    list_filter = ["role", "is_staff", "deleted_at"]
    search_fields = ["email", "first_name", "last_name"]

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Jméno", {"fields": ("first_name", "last_name")}),
        ("Role a stav", {"fields": ("role", "is_active", "is_staff", "is_superuser", "deleted_at")}),
        ("Časy", {"fields": ("last_seen_at", "date_joined")}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "first_name", "last_name", "role", "password1", "password2"),
        }),
    )
    readonly_fields = ["last_seen_at", "date_joined"]
