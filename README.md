# CareerBridge — Job & Internship Portal (Django + PostgreSQL)

A full-stack **Job & Internship Portal** web application built with **Django** and **PostgreSQL**, packaged for cloud deployment with Gunicorn, WhiteNoise, Docker Compose, and Render Blueprint support.

## Features

- **Role-Based Accounts**: Register as either a **Candidate** or an **Employer** (with company validation).
- **Job & Internship Discovery**: Filter active listings by keyword/skill, city/remote location, job type (`Internship`, `Full Time`, `Part Time`, `Contract`), and work mode (`On-site`, `Remote`, `Hybrid`).
- **One-Click Application & Tracking**: Candidates apply with a cover note and GitHub/resume link, and track real-time application statuses (`Applied`, `Under Review`, `Shortlisted`, `Not Selected`).
- **Database-Level Integrity**: Enforces unique applications per candidate & job (`UniqueConstraint`) and uses composite database indexes for fast queries.
- **Employer Dashboard**: Employers publish/edit/delete openings and review/update applicant statuses inline.
- **Production & PostgreSQL Ready**: Configured with `psycopg`, `dj-database-url`, `WhiteNoise`, `Gunicorn`, `/health/` database health check endpoint, `Dockerfile`, `docker-compose.yml`, `Procfile`, and `render.yaml`.

## Tech Stack

- **Backend**: Python 3.12, Django, Gunicorn, WhiteNoise
- **Database**: PostgreSQL (`psycopg` + `dj-database-url`, with SQLite fallback when no Postgres env var is set)
- **Frontend**: Django Templates, Bootstrap 5, JavaScript, Custom CSS
- **Deployment**: Docker / Docker Compose, Render (`render.yaml`), Railway / Heroku (`Procfile`)

## Running Locally with PostgreSQL (Docker Compose)

```bash
git clone https://github.com/vijaykryadav2/django-job-portal-postgres.git
cd django-job-portal-postgres
docker compose up --build
```

Then run migrations and optional sample data in another terminal:

```bash
docker compose exec web python manage.py migrate
docker compose exec web python manage.py seed_jobs
```

## Running Locally without Docker

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env       # Set DATABASE_URL to your PostgreSQL connection string (or remove for SQLite)
python manage.py migrate
python manage.py seed_jobs
python manage.py runserver
```

## Deploying Online (Free Render + Managed PostgreSQL)

1. Push this repository to GitHub (already connected at `https://github.com/vijaykryadav2/django-job-portal-postgres`).
2. Log in to [Render](https://render.com/), click **New + -> Blueprint**, and select this repository.
3. Render automatically provisions the free **PostgreSQL** database and **Web Service** using `render.yaml`, runs migrations, and gives you a live `https://*.onrender.com` URL.

## Running Tests

```bash
python manage.py test
```

## Author

**Vijay Kumar Yadav** — Python & Django Developer  
GitHub: [https://github.com/vijaykryadav2](https://github.com/vijaykryadav2)
