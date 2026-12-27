from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import IntegrityError, connection, transaction
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ApplicationForm, JobForm, RegisterForm
from .models import Application, Job, UserProfile


def _get_or_create_profile(user):
    profile, _ = UserProfile.objects.get_or_create(user=user)
    return profile


def health_check(request):
    """Verify web service and database connectivity (used by cloud health checks)."""
    connection.ensure_connection()
    vendor = connection.vendor
    return JsonResponse({"status": "ok", "database": vendor})


def job_list(request):
    """Public job board with search, type/mode filtering, and pagination."""
    query = request.GET.get("q", "").strip()
    job_type = request.GET.get("job_type", "").strip()
    work_mode = request.GET.get("work_mode", "").strip()
    location = request.GET.get("location", "").strip()

    jobs_qs = (
        Job.objects.filter(is_active=True)
        .select_related("employer")
        .annotate(application_count=Count("applications"))
        .order_by("-created_at")
    )

    if query:
        jobs_qs = jobs_qs.filter(
            Q(title__icontains=query)
            | Q(company_name__icontains=query)
            | Q(skills_required__icontains=query)
            | Q(description__icontains=query)
        )
    if job_type in dict(Job.JOB_TYPE_CHOICES):
        jobs_qs = jobs_qs.filter(job_type=job_type)
    if work_mode in dict(Job.WORK_MODE_CHOICES):
        jobs_qs = jobs_qs.filter(work_mode=work_mode)
    if location:
        jobs_qs = jobs_qs.filter(location__icontains=location)

    paginator = Paginator(jobs_qs, 6)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "total_jobs": jobs_qs.count(),
        "query": query,
        "job_type": job_type,
        "work_mode": work_mode,
        "location": location,
        "job_type_choices": Job.JOB_TYPE_CHOICES,
        "work_mode_choices": Job.WORK_MODE_CHOICES,
    }
    return render(request, "jobs/job_list.html", context)


def job_detail(request, slug):
    """Display job details and allow candidates to submit an application."""
    job = get_object_or_404(Job.objects.select_related("employer"), slug=slug)
    existing_application = None
    if request.user.is_authenticated:
        existing_application = Application.objects.filter(
            job=job, applicant=request.user
        ).first()

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect(f"/accounts/login/?next={request.path}")

        if request.user == job.employer:
            messages.warning(request, "Employers cannot apply to their own job posting.")
            return redirect("jobs:job_detail", slug=job.slug)

        if not job.is_active:
            messages.warning(request, "This job listing is currently closed.")
            return redirect("jobs:job_detail", slug=job.slug)

        if existing_application is not None:
            messages.info(request, "You have already applied to this position.")
            return redirect("jobs:job_detail", slug=job.slug)

        form = ApplicationForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.applicant = request.user
            try:
                with transaction.atomic():
                    application.save()
                messages.success(request, "Application submitted successfully!")
            except IntegrityError:
                messages.info(request, "You have already applied to this position.")
            return redirect("jobs:job_detail", slug=job.slug)
    else:
        form = ApplicationForm()

    context = {
        "job": job,
        "form": form,
        "existing_application": existing_application,
    }
    return render(request, "jobs/job_detail.html", context)


@login_required
def job_create(request):
    """Allow employers (or staff) to publish a new job or internship."""
    profile = _get_or_create_profile(request.user)
    if profile.role != UserProfile.ROLE_EMPLOYER and not request.user.is_staff:
        raise PermissionDenied("Only employer accounts can post job openings.")

    if request.method == "POST":
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.employer = request.user
            job.save()
            messages.success(request, f'Job "{job.title}" published!')
            return redirect("jobs:job_detail", slug=job.slug)
    else:
        initial = {"company_name": profile.company_name} if profile.company_name else {}
        form = JobForm(initial=initial)

    return render(
        request,
        "jobs/job_form.html",
        {"form": form, "title": "Post a Job / Internship", "submit_label": "Publish Job"},
    )


@login_required
def job_update(request, slug):
    """Update an existing job owned by the logged-in employer."""
    job = get_object_or_404(Job, slug=slug)
    if job.employer != request.user and not request.user.is_staff:
        raise PermissionDenied("You can only edit your own job postings.")

    if request.method == "POST":
        form = JobForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, f'Job "{job.title}" updated.')
            return redirect("jobs:job_detail", slug=job.slug)
    else:
        form = JobForm(instance=job)

    return render(
        request,
        "jobs/job_form.html",
        {"form": form, "job": job, "title": "Edit Job Posting", "submit_label": "Save Changes"},
    )


@login_required
def job_delete(request, slug):
    """Delete an existing job owned by the logged-in employer."""
    job = get_object_or_404(Job, slug=slug)
    if job.employer != request.user and not request.user.is_staff:
        raise PermissionDenied("You can only delete your own job postings.")

    if request.method == "POST":
        title = job.title
        job.delete()
        messages.success(request, f'Job "{title}" deleted.')
        return redirect("jobs:employer_dashboard")

    return render(request, "jobs/job_confirm_delete.html", {"job": job})


@login_required
def employer_dashboard(request):
    """Dashboard for employers to manage posted jobs and review applicants."""
    profile = _get_or_create_profile(request.user)
    if profile.role != UserProfile.ROLE_EMPLOYER and not request.user.is_staff:
        raise PermissionDenied("Employer dashboard is only available to employer accounts.")

    posted_jobs = (
        Job.objects.filter(employer=request.user)
        .prefetch_related("applications__applicant")
        .annotate(application_count=Count("applications"))
        .order_by("-created_at")
    )
    return render(
        request,
        "jobs/employer_dashboard.html",
        {
            "posted_jobs": posted_jobs,
            "status_choices": Application.STATUS_CHOICES,
        },
    )


@login_required
@require_POST
def update_application_status(request, pk):
    """Allow an employer to update an applicant's status."""
    application = get_object_or_404(
        Application.objects.select_related("job"), pk=pk
    )
    if application.job.employer != request.user and not request.user.is_staff:
        raise PermissionDenied("Only the job owner can update application status.")

    new_status = request.POST.get("status")
    if new_status in dict(Application.STATUS_CHOICES):
        application.status = new_status
        application.save(update_fields=["status"])
        messages.success(
            request,
            f"Updated {application.applicant.username}'s status to {application.get_status_display()}.",
        )
    return redirect("jobs:employer_dashboard")


@login_required
def my_applications(request):
    """Display jobs the current user has applied for."""
    applications = Application.objects.filter(applicant=request.user).select_related(
        "job"
    )
    return render(
        request,
        "jobs/my_applications.html",
        {"applications": applications},
    )


def register_view(request):
    """Register a candidate or employer account."""
    if request.user.is_authenticated:
        return redirect("jobs:job_list")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(
                user=user,
                role=form.cleaned_data["role"],
                company_name=form.cleaned_data.get("company_name", "").strip(),
            )
            login(request, user)
            messages.success(request, "Account created! Welcome to CareerBridge.")
            if form.cleaned_data["role"] == UserProfile.ROLE_EMPLOYER:
                return redirect("jobs:employer_dashboard")
            return redirect("jobs:job_list")
    else:
        form = RegisterForm()

    return render(request, "jobs/register.html", {"form": form})
