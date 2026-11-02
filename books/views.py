from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BookForm
from .models import Book


def _can_edit(user, book):
    """A user may change a book if they own it, or if they are an admin."""
    return book.owner_id == user.id or user.is_admin


@login_required
def book_list(request):
    """All books, newest first, PAGINATED.

    We never send the whole table to the browser. Paginator adds LIMIT/OFFSET
    to the SQL query, so one page = a few rows, regardless of table size.
    This is the fix for the "algorithm complexity / unbounded list" problem.
    """
    books = Book.objects.select_related("owner").order_by("-created_at")
    paginator = Paginator(books, settings.BOOKS_PER_PAGE)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "books/book_list.html", {"page": page})


@login_required
def book_create(request):
    if request.method == "POST":
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save(commit=False)
            book.owner = request.user
            book.save()
            messages.success(request, "Kniha byla přidána.")
            return redirect("book_list")
    else:
        form = BookForm()
    return render(request, "books/book_form.html", {"form": form, "title": "Nová kniha"})


@login_required
def book_update(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if not _can_edit(request.user, book):
        raise PermissionDenied("Můžete upravovat jen vlastní knihy.")
    if request.method == "POST":
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, "Kniha byla upravena.")
            return redirect("book_list")
    else:
        form = BookForm(instance=book)
    return render(request, "books/book_form.html", {"form": form, "title": "Upravit knihu"})


@login_required
def book_delete(request, pk):
    # Destructive -> require POST so it can't be triggered by a stray GET/link,
    # and check ownership ON THE SERVER (not just by hiding the button).
    if request.method != "POST":
        raise PermissionDenied("Použijte tlačítko (POST).")
    book = get_object_or_404(Book, pk=pk)
    if not _can_edit(request.user, book):
        raise PermissionDenied("Můžete mazat jen vlastní knihy.")
    book.delete()
    messages.success(request, "Kniha byla smazána.")
    return redirect("book_list")
