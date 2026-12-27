from django.contrib.auth import get_user_model
from django.db import models
from django.urls import reverse
from django.utils.text import slugify

User = get_user_model()


class UserProfile(models.Model):
    """Profile storing role (candidate or employer) and details."""

    ROLE_CANDIDATE = "candidate"
    ROLE_EMPLOYER = "employer"
    ROLE_CHOICES = (
        (ROLE_CANDIDATE, "Candidate"),
        (ROLE_EMPLOYER, "Employer"),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(
        max_length=20, choices=ROLE_CHOICES, default=ROLE_CANDIDATE
    )
    company_name = models.CharField(max_length=150, blank=True)
    location = models.CharField(max_length=120, blank=True)
    skills = models.CharField(max_length=250, blank=True)
    bio = models.TextField(blank=True)

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"


class Job(models.Model):
    """Job or internship listing posted by an employer."""

    TYPE_INTERNSHIP = "internship"
    TYPE_FULL_TIME = "full_time"
    TYPE_PART_TIME = "part_time"
    TYPE_CONTRACT = "contract"
    JOB_TYPE_CHOICES = (
        (TYPE_INTERNSHIP, "Internship"),
        (TYPE_FULL_TIME, "Full Time"),
        (TYPE_PART_TIME, "Part Time"),
        (TYPE_CONTRACT, "Contract"),
    )

    MODE_ONSITE = "onsite"
    MODE_REMOTE = "remote"
    MODE_HYBRID = "hybrid"
    WORK_MODE_CHOICES = (
        (MODE_ONSITE, "On-site"),
        (MODE_REMOTE, "Remote"),
        (MODE_HYBRID, "Hybrid"),
    )

    employer = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="posted_jobs"
    )
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=230, unique=True, blank=True)
    company_name = models.CharField(max_length=150)
    location = models.CharField(max_length=120)
    job_type = models.CharField(
        max_length=20, choices=JOB_TYPE_CHOICES, default=TYPE_INTERNSHIP
    )
    work_mode = models.CharField(
        max_length=20, choices=WORK_MODE_CHOICES, default=MODE_ONSITE
    )
    salary_or_stipend = models.CharField(
        max_length=100,
        blank=True,
        help_text="e.g. ₹15,000/month or 6-8 LPA",
    )
    skills_required = models.CharField(
        max_length=250,
        help_text="Comma-separated skills, e.g. Python, Django, PostgreSQL",
    )
    description = models.TextField()
    deadline = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["-created_at"]),
            models.Index(fields=["job_type", "is_active"]),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(f"{self.title}-{self.company_name}")[:200] or "job"
            slug = base_slug
            counter = 1
            while Job.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def skills_list(self):
        return [s.strip() for s in self.skills_required.split(",") if s.strip()]

    def get_absolute_url(self):
        return reverse("jobs:job_detail", kwargs={"slug": self.slug})

    def __str__(self):
        return f"{self.title} at {self.company_name}"


class Application(models.Model):
    """Candidate application to a job posting."""

    STATUS_APPLIED = "applied"
    STATUS_REVIEWED = "reviewed"
    STATUS_SHORTLISTED = "shortlisted"
    STATUS_REJECTED = "rejected"
    STATUS_CHOICES = (
        (STATUS_APPLIED, "Applied"),
        (STATUS_REVIEWED, "Under Review"),
        (STATUS_SHORTLISTED, "Shortlisted"),
        (STATUS_REJECTED, "Not Selected"),
    )

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="applications")
    applicant = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="job_applications"
    )
    resume_url = models.URLField(
        blank=True,
        help_text="Link to your GitHub, portfolio, or online resume.",
    )
    cover_note = models.TextField()
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default=STATUS_APPLIED
    )
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-applied_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["job", "applicant"],
                name="unique_job_application",
            )
        ]

    def __str__(self):
        return f"{self.applicant.username} -> {self.job.title}"
