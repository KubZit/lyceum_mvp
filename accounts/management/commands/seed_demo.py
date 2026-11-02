"""Populate the database with demo data so the app is not empty.

    python manage.py seed_demo

Creates an admin, a couple of normal users, and enough books to show
pagination. Safe to run repeatedly (uses get_or_create).
"""

from django.core.management.base import BaseCommand

from accounts.models import User
from books.models import Book

DEMO_PASSWORD = "Heslo1234!"


class Command(BaseCommand):
    help = "Create demo users and books."

    def handle(self, *args, **options):
        admin, created = User.objects.get_or_create(
            email="admin@example.com",
            defaults={"first_name": "Alena", "last_name": "Adminová",
                      "role": User.Role.ADMIN, "is_staff": True},
        )
        if created:
            admin.set_password(DEMO_PASSWORD)
            admin.save()

        people = [
            ("petr@example.com", "Petr", "Novák"),
            ("jana@example.com", "Jana", "Svobodová"),
        ]
        users = [admin]
        for email, first, last in people:
            u, created = User.objects.get_or_create(
                email=email,
                defaults={"first_name": first, "last_name": last},
            )
            if created:
                u.set_password(DEMO_PASSWORD)
                u.save()
            users.append(u)

        titles = [
            ("Python pro začátečníky", "Jan Dvořák", 2021),
            ("Algoritmy srozumitelně", "Aditya Bhargava", 2017),
            ("Čistý kód", "Robert C. Martin", 2008),
            ("SQL za 24 hodin", "Ryan Stephens", 2016),
            ("Webové aplikace v Django", "William Vincent", 2022),
            ("Kybernetická bezpečnost", "Pavel Novotný", 2020),
            ("Jak funguje internet", "Petra Malá", 2019),
            ("Datové struktury", "Mark Weiss", 2014),
        ]
        for i, (title, author, year) in enumerate(titles):
            Book.objects.get_or_create(
                title=title,
                defaults={"author": author, "year": year,
                          "owner": users[i % len(users)]},
            )

        self.stdout.write(self.style.SUCCESS(
            f"Hotovo. Přihlaste se jako admin@example.com / {DEMO_PASSWORD}"
        ))
