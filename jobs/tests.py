from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from .models import Application, Job, UserProfile

User = get_user_model()


class JobPortalTests(TestCase):
    def setUp(self):
        self.employer = User.objects.create_user(
            username="employer1", email="hr@company.com", password="Password123!"
        )
        UserProfile.objects.create(
            user=self.employer,
            role=UserProfile.ROLE_EMPLOYER,
            company_name="Acme Tech",
        )
        self.other_employer = User.objects.create_user(
            username="employer2", email="hr2@company.com", password="Password123!"
        )
        UserProfile.objects.create(
            user=self.other_employer,
            role=UserProfile.ROLE_EMPLOYER,
            company_name="Other Tech",
        )
        self.candidate = User.objects.create_user(
            username="vijay_dev", email="vy577136@gmail.com", password="Password123!"
        )
        UserProfile.objects.create(
            user=self.candidate,
            role=UserProfile.ROLE_CANDIDATE,
        )
        self.job = Job.objects.create(
            employer=self.employer,
            title="Python Django Intern",
            company_name="Acme Tech",
            location="Remote",
            job_type=Job.TYPE_INTERNSHIP,
            work_mode=Job.MODE_REMOTE,
            salary_or_stipend="₹15,000/month",
            skills_required="Python, Django, PostgreSQL",
            description="Assist in building backend services with Django and PostgreSQL.",
        )

    def test_health_check_endpoint(self):
        resp = self.client.get(reverse("health_check"))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["status"], "ok")

    def test_job_list_and_search_filters(self):
        resp = self.client.get(reverse("jobs:job_list"), {"q": "PostgreSQL"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Python Django Intern")

        empty_resp = self.client.get(reverse("jobs:job_list"), {"q": "RustKernel"})
        self.assertNotContains(empty_resp, "Python Django Intern")

    def test_candidate_can_apply_once_and_view_my_applications(self):
        self.client.force_login(self.candidate)
        detail_url = reverse("jobs:job_detail", kwargs={"slug": self.job.slug})

        apply_resp = self.client.post(
            detail_url,
            {
                "resume_url": "https://github.com/vijaykryadav2",
                "cover_note": "I build web apps with Django, DRF, and PostgreSQL.",
            },
            follow=True,
        )
        self.assertEqual(apply_resp.status_code, 200)
        self.assertEqual(
            Application.objects.filter(job=self.job, applicant=self.candidate).count(),
            1,
        )

        # Duplicate application at DB level is blocked by UniqueConstraint
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Application.objects.create(
                    job=self.job,
                    applicant=self.candidate,
                    cover_note="Duplicate attempt",
                )

        apps_resp = self.client.get(reverse("jobs:my_applications"))
        self.assertEqual(apps_resp.status_code, 200)
        self.assertContains(apps_resp, "Python Django Intern")

    def test_employer_can_create_edit_update_status_and_delete_job(self):
        self.client.force_login(self.employer)
        create_resp = self.client.post(
            reverse("jobs:job_create"),
            {
                "title": "Backend Engineer",
                "company_name": "Acme Tech",
                "location": "Lucknow",
                "job_type": Job.TYPE_FULL_TIME,
                "work_mode": Job.MODE_ONSITE,
                "salary_or_stipend": "6 LPA",
                "skills_required": "Python, PostgreSQL, Docker",
                "description": "Full-time backend engineering role.",
                "is_active": True,
            },
        )
        self.assertEqual(create_resp.status_code, 302)
        new_job = Job.objects.get(title="Backend Engineer")

        # Candidate cannot access employer dashboard
        self.client.force_login(self.candidate)
        self.assertEqual(
            self.client.get(reverse("jobs:employer_dashboard")).status_code, 403
        )
        self.assertEqual(
            self.client.get(reverse("jobs:job_create")).status_code, 403
        )

        # Other employer cannot edit/delete this job
        self.client.force_login(self.other_employer)
        self.assertEqual(
            self.client.get(
                reverse("jobs:job_update", kwargs={"slug": new_job.slug})
            ).status_code,
            403,
        )

        # Candidate applies, employer updates status
        app = Application.objects.create(
            job=self.job,
            applicant=self.candidate,
            cover_note="Strong backend experience with Django.",
        )
        self.client.force_login(self.employer)
        status_resp = self.client.post(
            reverse("jobs:update_application_status", kwargs={"pk": app.pk}),
            {"status": Application.STATUS_SHORTLISTED},
        )
        self.assertEqual(status_resp.status_code, 302)
        app.refresh_from_db()
        self.assertEqual(app.status, Application.STATUS_SHORTLISTED)

        # Delete created job
        del_resp = self.client.post(
            reverse("jobs:job_delete", kwargs={"slug": new_job.slug})
        )
        self.assertEqual(del_resp.status_code, 302)
        self.assertFalse(Job.objects.filter(pk=new_job.pk).exists())
