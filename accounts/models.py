"""User model and manager.

We use a custom user model so that the e-mail address is the login
identifier (no separate username), matching the project's data model.
Django strongly recommends setting a custom user model at the start of a
project: https://docs.djangoproject.com/en/4.2/topics/auth/customizing/
"""

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone


class UserManager(BaseUserManager):
    """Creates users keyed on e-mail.

    Subclassing BaseUserManager (not plain Manager) gives us
    `normalize_email` and `get_by_natural_key`, which Django's auth backend
    needs to look a user up by their USERNAME_FIELD (the e-mail).
    """

    use_in_migrations = True

    def _create_user(self, email, password, **extra):
        if not email:
            raise ValueError("Users must have an e-mail address.")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra)
        # set_password hashes with PBKDF2 (salted) - never store plaintext.
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra):
        extra.setdefault("role", User.Role.USER)
        extra.setdefault("is_staff", False)
        extra.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra)

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault("role", User.Role.ADMIN)
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        return self._create_user(email, password, **extra)

    # Convenience querysets ------------------------------------------------
    def active(self):
        """Users that have not been soft-deleted."""
        return self.filter(deleted_at__isnull=True)


class User(AbstractBaseUser, PermissionsMixin):
    class Role(models.TextChoices):
        ADMIN = "admin", "Administrátor"
        USER = "user", "Uživatel"

    email = models.EmailField("e-mail", unique=True)
    first_name = models.CharField("jméno", max_length=150, blank=True)
    last_name = models.CharField("příjmení", max_length=150, blank=True)

    role = models.CharField(
        "role", max_length=10, choices=Role.choices, default=Role.USER
    )

    last_seen_at = models.DateTimeField("naposledy viděn", null=True, blank=True)
    # Soft delete: set a timestamp instead of deleting the row, so an admin
    # can restore the account. NULL means the account is live.
    deleted_at = models.DateTimeField("smazáno", null=True, blank=True)

    is_active = models.BooleanField("aktivní", default=True)
    is_staff = models.BooleanField("přístup do adminu", default=False)
    date_joined = models.DateTimeField("registrován", default=timezone.now)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []  # e-mail + password are already required

    objects = UserManager()

    class Meta:
        verbose_name = "uživatel"
        verbose_name_plural = "uživatelé"
        ordering = ["email"]

    def __str__(self):
        return self.email

    @property
    def full_name(self):
        name = f"{self.first_name} {self.last_name}".strip()
        return name or self.email

    @property
    def is_admin(self):
        """Single source of truth for the "is this an admin?" check.

        Server-side role checks like this one are what protect destructive
        actions - never rely on hiding a button in the template.
        """
        return self.role == self.Role.ADMIN or self.is_superuser

    @property
    def is_deleted(self):
        return self.deleted_at is not None

    def soft_delete(self):
        self.deleted_at = timezone.now()
        self.is_active = False  # blocks login while soft-deleted
        self.save(update_fields=["deleted_at", "is_active"])

    def restore(self):
        self.deleted_at = None
        self.is_active = True
        self.save(update_fields=["deleted_at", "is_active"])
