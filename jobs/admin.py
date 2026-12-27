from django.contrib import admin

from .models import Application, Job, UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "company_name", "location")
    list_filter = ("role",)
    search_fields = ("user__username", "company_name", "skills")


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "company_name",
        "job_type",
        "work_mode",
        "location",
        "is_active",
        "created_at",
    )
    list_filter = ("job_type", "work_mode", "is_active", "created_at")
    search_fields = ("title", "company_name", "location", "skills_required")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ("applicant", "job", "status", "applied_at")
    list_filter = ("status", "applied_at")
    search_fields = ("applicant__username", "job__title", "job__company_name")


admin.site.site_header = "CareerBridge PostgreSQL Admin"
