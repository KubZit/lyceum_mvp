from django.contrib import admin

from .models import Book


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ["title", "author", "isbn", "publisher", "year", "owner", "created_at"]
    search_fields = ["title", "author", "isbn", "publisher"]
    list_filter = ["year"]
