from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from jobs.models import Job, UserProfile

User = get_user_model()


class Command(BaseCommand):
    help = "Seed sample employer accounts and job/internship listings."

    def handle(self, *args, **options):
        employer, created = User.objects.get_or_create(
            username="techcorp_hr",
            defaults={
                "email": "hr@techcorp.example.com",
                "first_name": "Ananya",
                "last_name": "Verma",
            },
        )
        if created:
            employer.set_password("DemoPass123!")
            employer.save()

        UserProfile.objects.get_or_create(
            user=employer,
            defaults={
                "role": UserProfile.ROLE_EMPLOYER,
                "company_name": "TechCorp India",
                "location": "Bengaluru",
            },
        )

        jobs_data = [
            {
                "title": "Python Django Backend Intern",
                "company_name": "TechCorp India",
                "location": "Bengaluru, India",
                "job_type": Job.TYPE_INTERNSHIP,
                "work_mode": Job.MODE_HYBRID,
                "salary_or_stipend": "₹15,000 - ₹20,000 / month",
                "skills_required": "Python, Django, Django REST Framework, PostgreSQL, Git",
                "description": (
                    "Work with our backend engineering team to build REST APIs using "
                    "Django and PostgreSQL, write unit tests, and maintain clean Git workflows."
                ),
            },
            {
                "title": "Junior Python Web Developer",
                "company_name": "CloudNova Labs",
                "location": "Remote (India)",
                "job_type": Job.TYPE_FULL_TIME,
                "work_mode": Job.MODE_REMOTE,
                "salary_or_stipend": "4.5 - 6.5 LPA",
                "skills_required": "Python, Django, SQL, HTML, CSS, JavaScript",
                "description": (
                    "Build scalable web applications with Django templates, relational SQL "
                    "schemas, and responsive UI components."
                ),
            },
            {
                "title": "REST API Trainee Engineer",
                "company_name": "FinStack Solutions",
                "location": "Noida, India",
                "job_type": Job.TYPE_INTERNSHIP,
                "work_mode": Job.MODE_ONSITE,
                "salary_or_stipend": "₹12,000 / month",
                "skills_required": "Python, DRF, PostgreSQL, Postman, GitHub",
                "description": (
                    "Design, document, and test JSON APIs using Django REST Framework "
                    "and Postman collections."
                ),
            },
        ]

        for item in jobs_data:
            Job.objects.get_or_create(
                title=item["title"],
                company_name=item["company_name"],
                defaults={
                    "employer": employer,
                    "location": item["location"],
                    "job_type": item["job_type"],
                    "work_mode": item["work_mode"],
                    "salary_or_stipend": item["salary_or_stipend"],
                    "skills_required": item["skills_required"],
                    "description": item["description"],
                },
            )

        self.stdout.write(self.style.SUCCESS("Sample jobs seeded successfully."))
