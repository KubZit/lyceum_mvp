from django.test import TestCase
from django.urls import reverse

from accounts.models import User


class UserModelTests(TestCase):
    def test_email_is_normalized_and_login_field(self):
        u = User.objects.create_user("Jan@Example.COM", "Heslo1234!")
        self.assertEqual(u.email, "Jan@example.com")  # domain lower-cased
        self.assertEqual(User.USERNAME_FIELD, "email")

    def test_password_is_hashed_not_plaintext(self):
        u = User.objects.create_user("a@example.com", "Heslo1234!")
        self.assertNotEqual(u.password, "Heslo1234!")
        self.assertTrue(u.check_password("Heslo1234!"))

    def test_soft_delete_and_restore(self):
        u = User.objects.create_user("a@example.com", "Heslo1234!")
        u.soft_delete()
        self.assertTrue(u.is_deleted)
        self.assertFalse(u.is_active)
        self.assertNotIn(u, User.objects.active())
        u.restore()
        self.assertFalse(u.is_deleted)
        self.assertIn(u, User.objects.active())


class LoginFlowTests(TestCase):
    def test_can_log_in_through_the_login_view(self):
        # Exercises the real auth backend (get_by_natural_key), not force_login.
        User.objects.create_user("jana@example.com", "Heslo1234!")
        resp = self.client.post(
            reverse("login"),
            {"username": "jana@example.com", "password": "Heslo1234!"},
        )
        self.assertRedirects(resp, reverse("book_list"))
        self.assertIn("_auth_user_id", self.client.session)

    def test_wrong_password_is_rejected(self):
        User.objects.create_user("jana@example.com", "Heslo1234!")
        resp = self.client.post(
            reverse("login"),
            {"username": "jana@example.com", "password": "spatne"},
        )
        self.assertEqual(resp.status_code, 200)  # re-renders form
        self.assertNotIn("_auth_user_id", self.client.session)


class UserDeletePermissionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("u@example.com", "Heslo1234!")
        self.victim = User.objects.create_user("v@example.com", "Heslo1234!")
        self.admin = User.objects.create_superuser("admin@example.com", "Heslo1234!")

    def test_normal_user_cannot_soft_delete_others(self):
        self.client.force_login(self.user)
        resp = self.client.post(reverse("user_delete", args=[self.victim.pk]))
        self.assertEqual(resp.status_code, 403)
        self.victim.refresh_from_db()
        self.assertFalse(self.victim.is_deleted)

    def test_admin_can_soft_delete(self):
        self.client.force_login(self.admin)
        resp = self.client.post(reverse("user_delete", args=[self.victim.pk]))
        self.assertRedirects(resp, reverse("user_list"))
        self.victim.refresh_from_db()
        self.assertTrue(self.victim.is_deleted)

    def test_admin_cannot_delete_self(self):
        self.client.force_login(self.admin)
        self.client.post(reverse("user_delete", args=[self.admin.pk]))
        self.admin.refresh_from_db()
        self.assertFalse(self.admin.is_deleted)


class AdminUserCreateTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser("admin@example.com", "Heslo1234!")
        self.normal = User.objects.create_user("u@example.com", "Heslo1234!")

    def test_non_admin_cannot_open_or_post(self):
        self.client.force_login(self.normal)
        self.assertEqual(self.client.get(reverse("user_create")).status_code, 403)
        resp = self.client.post(reverse("user_create"), {
            "email": "new@example.com", "first_name": "N", "last_name": "N",
            "role": "user", "password": "Heslo1234!",
        })
        self.assertEqual(resp.status_code, 403)
        self.assertFalse(User.objects.filter(email="new@example.com").exists())

    def test_admin_creates_student_who_can_log_in(self):
        self.client.force_login(self.admin)
        resp = self.client.post(reverse("user_create"), {
            "email": "student@example.com", "first_name": "Žák", "last_name": "Nový",
            "role": "user", "password": "SilneHeslo123",
        })
        self.assertRedirects(resp, reverse("user_list"))
        student = User.objects.get(email="student@example.com")
        self.assertEqual(student.role, "user")
        self.assertTrue(student.check_password("SilneHeslo123"))

    def test_blank_password_is_generated(self):
        self.client.force_login(self.admin)
        resp = self.client.post(reverse("user_create"), {
            "email": "gen@example.com", "first_name": "G", "last_name": "G",
            "role": "user", "password": "",
        }, follow=True)
        student = User.objects.get(email="gen@example.com")
        self.assertTrue(student.has_usable_password())
        # The generated password is surfaced to the admin once.
        self.assertContains(resp, "Vygenerované heslo")

    def test_weak_typed_password_is_rejected(self):
        self.client.force_login(self.admin)
        resp = self.client.post(reverse("user_create"), {
            "email": "weak@example.com", "first_name": "W", "last_name": "W",
            "role": "user", "password": "123",
        })
        self.assertEqual(resp.status_code, 200)  # form redisplayed with errors
        self.assertFalse(User.objects.filter(email="weak@example.com").exists())

    def test_duplicate_email_rejected(self):
        self.client.force_login(self.admin)
        resp = self.client.post(reverse("user_create"), {
            "email": "u@example.com", "first_name": "X", "last_name": "X",
            "role": "user", "password": "SilneHeslo123",
        })
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(User.objects.filter(email="u@example.com").count(), 1)
