from django.urls import path

from . import views

urlpatterns = [
    path("", views.book_list, name="book_list"),
    path("nova/", views.book_create, name="book_create"),
    path("<int:pk>/upravit/", views.book_update, name="book_update"),
    path("<int:pk>/smazat/", views.book_delete, name="book_delete"),
]
