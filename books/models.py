from django.conf import settings
from django.db import models


class Book(models.Model):
    """A minimal resource so we can demonstrate CRUD and pagination.

    `owner` lets us show a real ownership check: a normal user may edit or
    delete only their own books, an admin may touch any book.
    """

    title = models.CharField("název", max_length=200)
    author = models.CharField("autor", max_length=200)
    isbn = models.CharField(
        "ISBN",
        max_length=17,
        blank=True,
        default="",
        help_text="ISBN-10 nebo ISBN-13; pomlčky jsou povolené.",
    )
    publisher = models.CharField("Publisher", max_length=200, blank=True, default="")
    year = models.PositiveIntegerField("rok vydání", null=True, blank=True)

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="books",
        verbose_name="vlastník",
    )
    created_at = models.DateTimeField("vytvořeno", auto_now_add=True)

    class Meta:
        verbose_name = "kniha"
        verbose_name_plural = "knihy"
        ordering = ["title"]

    def __str__(self):
        return self.title
