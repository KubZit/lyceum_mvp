from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from books.models import Book


class BookPermissionTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("owner@example.com", "Heslo1234!")
        self.other = User.objects.create_user("other@example.com", "Heslo1234!")
        self.admin = User.objects.create_superuser("admin@example.com", "Heslo1234!")
        self.book = Book.objects.create(title="Test", author="A", owner=self.owner)

    def test_stranger_cannot_delete_someone_elses_book(self):
        # The heart of the "broken access control" lesson: the server must
        # reject this even if the attacker crafts the POST by hand.
        self.client.force_login(self.other)
        resp = self.client.post(reverse("book_delete", args=[self.book.pk]))
        self.assertEqual(resp.status_code, 403)
        self.assertTrue(Book.objects.filter(pk=self.book.pk).exists())

    def test_owner_can_delete_own_book(self):
        self.client.force_login(self.owner)
        resp = self.client.post(reverse("book_delete", args=[self.book.pk]))
        self.assertRedirects(resp, reverse("book_list"))
        self.assertFalse(Book.objects.filter(pk=self.book.pk).exists())

    def test_admin_can_delete_any_book(self):
        self.client.force_login(self.admin)
        resp = self.client.post(reverse("book_delete", args=[self.book.pk]))
        self.assertRedirects(resp, reverse("book_list"))

    def test_delete_requires_post_not_get(self):
        # A GET (e.g. a link or a prefetch) must never delete anything.
        self.client.force_login(self.owner)
        resp = self.client.get(reverse("book_delete", args=[self.book.pk]))
        self.assertEqual(resp.status_code, 403)
        self.assertTrue(Book.objects.filter(pk=self.book.pk).exists())

    def test_list_requires_login(self):
        resp = self.client.get(reverse("book_list"))
        self.assertEqual(resp.status_code, 302)  # -> login
