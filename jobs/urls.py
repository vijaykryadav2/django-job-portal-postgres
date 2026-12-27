from django.urls import path

from . import views

app_name = "jobs"

urlpatterns = [
    path("", views.job_list, name="job_list"),
    path("register/", views.register_view, name="register"),
    path("employer/dashboard/", views.employer_dashboard, name="employer_dashboard"),
    path("applications/", views.my_applications, name="my_applications"),
    path(
        "applications/<int:pk>/status/",
        views.update_application_status,
        name="update_application_status",
    ),
    path("jobs/new/", views.job_create, name="job_create"),
    path("jobs/<slug:slug>/", views.job_detail, name="job_detail"),
    path("jobs/<slug:slug>/edit/", views.job_update, name="job_update"),
    path("jobs/<slug:slug>/delete/", views.job_delete, name="job_delete"),
]
