# Student Management System — Flask + PostgreSQL

A production-structured Student Management System web application built with **Flask** and **PostgreSQL**.

This has been built, migrated, seeded, and functionally tested end‑to‑end (login, RBAC, CRUD, REST API, PDF
generation) against a real PostgreSQL database before being packaged, so the setup steps below are verified
to work as written.

> **Scope note:** This is a focused, working core of the much larger enterprise spec (AI features, Oracle,
> Kubernetes, microservices, 1M+ concurrent users, etc.). It covers the modules a real college actually uses
> day to day: authentication & role-based access, students, faculty, attendance, exams/marks & grading, fees,
> dashboards, a JSON REST API, and printable PDF reports (marksheets, ID cards). It's designed to be extended.

---

## Features

- **Authentication & RBAC** — Flask-Login sessions, 3 roles: `admin`, `faculty`, `student`, each with its own dashboard and permissions.
- **Student Management** — CRUD, search, filter by department, profile pages.
- **Faculty Management** — CRUD, directory, department assignment.
- **Attendance** — Mark attendance per subject/date, per-student attendance % and history.
- **Exams & Marks** — Create exams, bulk marks entry, automatic grade calculation (A+ to F).
- **Fees Management** — Fee structures per department/semester, payment recording, outstanding balance calculation.
- **Dashboards** — Role-specific dashboards with live stats (student counts, fee collections, attendance %, etc.).
- **Reports** — PDF marksheets and ID cards generated with ReportLab.
- **REST API** — JSON endpoints under `/api/v1/...` for students, faculty, departments, and stats.
- **Audit Log** — Basic login/logout and record-change logging.
- **Docker-ready** — `Dockerfile` + `docker-compose.yml` to run the app and PostgreSQL together with one command.

---

## Tech Stack

| Layer     | Technology                                   |
|-----------|-----------------------------------------------|
| Backend   | Flask 3, Flask-SQLAlchemy, Flask-Migrate (Alembic), Flask-Login, Flask-WTF |
| Database  | PostgreSQL 16 (psycopg2 driver)               |
| Frontend  | Jinja2 templates, Bootstrap 5, Bootstrap Icons |
| PDF       | ReportLab                                     |
| Server    | Gunicorn (production), Flask dev server (local) |

---

## Project Structure

```
sms_flask/
├── app/
│   ├── __init__.py          # App factory
│   ├── extensions.py        # db, migrate, login_manager
│   ├── models.py            # SQLAlchemy models
│   ├── forms.py             # WTForms forms
│   ├── utils.py             # RBAC decorator, audit logging
│   ├── blueprints/
│   │   ├── auth.py          # Login / logout
│   │   ├── dashboard.py     # Role-based dashboards
│   │   ├── students.py      # Student CRUD
│   │   ├── faculty.py       # Faculty CRUD
│   │   ├── attendance.py    # Attendance marking & reports
│   │   ├── marks.py         # Exams & marks entry
│   │   ├── fees.py          # Fee structures & payments
│   │   ├── reports.py       # PDF generation (marksheet, ID card)
│   │   └── api.py           # JSON REST API
│   ├── templates/           # Jinja2 templates (Bootstrap 5 UI)
│   └── static/               # CSS / uploads
├── migrations/               # Alembic migration scripts (generated)
├── scripts/
│   └── create_db.sql        # PostgreSQL DB/user creation script
├── config.py                 # Config classes (dev/prod/test)
├── run.py                    # App entry point
├── seed.py                   # Seeds admin user + sample data
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example               # Copy to .env and edit
└── .gitignore
```

---

## Setup — Option A: Local (no Docker)

### 1. Prerequisites
- Python 3.10+
- PostgreSQL 14+ installed and running

### 2. Create the database
Using the provided script (run as a Postgres superuser):
```bash
psql -U postgres -f scripts/create_db.sql
```
This creates:
- role `sms_user` / password `sms_password`
- database `sms_db` (and `sms_test_db` for tests)

> Adjust the username/password in `scripts/create_db.sql` **and** your `.env` if you want different credentials.

### 3. Create a virtual environment & install dependencies
```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Configure environment variables
```bash
cp .env.example .env
```
Open `.env` and set at minimum:
- `SECRET_KEY` — any long random string
- `DATABASE_URL` — must match the DB you created in step 2
- `ADMIN_USERNAME` / `ADMIN_EMAIL` / `ADMIN_PASSWORD` — the account `seed.py` will create

### 5. Run database migrations
```bash
export FLASK_APP=run.py         # Windows (PowerShell): $env:FLASK_APP="run.py"
flask db upgrade
```
(Migrations are already included under `migrations/`. If you change `app/models.py` later, generate a new
migration with `flask db migrate -m "message"` before running `flask db upgrade` again.)

### 6. Seed initial data
```bash
python seed.py
```
This creates:
- The admin user from your `.env` (`admin` / `Admin@123` by default)
- 5 sample departments, 4 sample subjects
- A sample faculty login: `faculty1` / `Faculty@123`
- A sample student login: `student1` / `Student@123`
- A sample fee structure

### 7. Run the app
```bash
python run.py
```
Visit **http://localhost:5000** and log in with the admin credentials above.

For production, use Gunicorn instead of the dev server:
```bash
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

---

## Setup — Option B: Docker (recommended)

This spins up PostgreSQL and the Flask app together, runs migrations, and seeds data automatically.

```bash
cp .env.example .env      # edit if you want different credentials
docker compose up --build
```

Visit **http://localhost:5000**. Data persists in the `sms_pgdata` Docker volume between restarts.

To stop:
```bash
docker compose down
```
To reset the database completely:
```bash
docker compose down -v
```

---

## Default Logins (after seeding)

| Role    | Username  | Password      |
|---------|-----------|---------------|
| Admin   | admin     | Admin@123     |
| Faculty | faculty1  | Faculty@123   |
| Student | student1  | Student@123   |

**Change these passwords before using this anywhere beyond local development.**

---

## REST API

All endpoints require an authenticated session (login via `/login` first; the API shares the same session
cookie as the web UI). Base path: `/api/v1`

| Method | Endpoint                      | Description                              | Access        |
|--------|--------------------------------|-------------------------------------------|---------------|
| GET    | `/api/v1/students`             | Paginated list of students                | Any logged-in user |
| GET    | `/api/v1/students/<id>`        | Student detail incl. marks & fees due     | Any logged-in user |
| GET    | `/api/v1/departments`          | List all departments                      | Any logged-in user |
| GET    | `/api/v1/faculty`               | List all active faculty                   | Any logged-in user |
| GET    | `/api/v1/stats/overview`        | Total students/faculty/departments        | Admin only    |

---

## Extending This Project

The codebase is intentionally modular (one blueprint per domain area) so it's straightforward to add more
of the modules from the original spec, for example:

- **Library / Hostel / Transport modules** — add new models + blueprint following the same pattern as `fees.py`.
- **AI features** (attendance prediction, chatbot, etc.) — call out to an LLM API from a new blueprint; keep it
  separate from core CRUD logic.
- **Notifications (Email/SMS/WhatsApp)** — add `Flask-Mail` or a provider SDK and trigger from relevant routes
  (e.g. after a fee payment or exam result).
- **OAuth / Google login** — add `Authlib` and a new `/login/google` route in `auth.py`.
- **Microservices / Kubernetes / Redis / horizontal scaling** — this app is stateless aside from the DB and
  file uploads, so it's a reasonable starting point for containerized horizontal scaling once traffic
  justifies it, but that infrastructure work is a separate project from this codebase.

---

## Running Tests

A `TestingConfig` is already wired up in `config.py` (uses `sms_test_db` and disables CSRF). Add tests under
a `tests/` directory using `pytest` and the app factory:

```python
from app import create_app
from app.extensions import db

app = create_app("testing")
```

---

## Troubleshooting

- **`psycopg2` fails to install** — install PostgreSQL dev headers first: `sudo apt install libpq-dev python3-dev` (Linux) or use `psycopg2-binary` (already in `requirements.txt`, which avoids this).
- **`flask db upgrade` errors about existing tables** — you likely already ran `db.create_all()` some other way; drop and recreate the database, or run `flask db stamp head` if the schema already matches.
- **Can't log in after seeding** — double check `.env` `ADMIN_USERNAME` / `ADMIN_PASSWORD` match what you're typing; re-run `python seed.py` after any `.env` changes (it won't overwrite an existing admin user — delete it from the DB first if you changed the password).
