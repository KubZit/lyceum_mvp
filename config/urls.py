from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("ucet/", include("accounts.urls")),
    path("", include("books.urls")),  # book list is the home page
]
