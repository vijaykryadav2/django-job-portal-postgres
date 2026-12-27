"""URL configuration for jobportal_project."""

from django.contrib import admin
from django.urls import include, path

from jobs.views import health_check

urlpatterns = [
    path("health/", health_check, name="health_check"),
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("jobs.urls")),
]
