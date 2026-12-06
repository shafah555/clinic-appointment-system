# CarePoint Clinic Appointment Management System (CAMS)

**Academic SDLC assignment demonstration — not a real clinic system.**

A small Flask web application demonstrating doctor search, appointment requests, appointment status management, demo billing, notifications, design patterns, tests, GitHub Actions, and a basic API.

## Features

1. Doctor directory and specialization search
2. Patient registration and sign-in with hashed passwords
3. Appointment booking requiring sign-in, with duplicate-slot prevention
4. Appointment status updates
5. Demo invoice generation
6. Notification centre
7. JSON API for doctors and appointments

## Technology

Python 3.12, Flask, Flask-SQLAlchemy, SQLite locally / PostgreSQL on Render with Neon, Pytest, Selenium example, GitHub Actions.

## Run locally (Windows PowerShell)

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -c "from app import app, db, Doctor; app.app_context().push(); db.create_all(); db.session.add_all([Doctor(name='Dr. Ayesha Rahman', specialization='Cardiology', fee=800), Doctor(name='Dr. Tanvir Hasan', specialization='Dermatology', fee=600), Doctor(name='Dr. Nusrat Jahan', specialization='Medicine', fee=500)]); db.session.commit()"
python app.py
```

Open http://127.0.0.1:5000

You can register a patient account, or sign in with the seeded demo account:

- Email: `patient@carepoint.demo`
- Password: `demo123`

Only signed-in patients can submit appointment requests. New accounts require a password of at least 8 characters.

If you use macOS/Linux, activate the environment with `source .venv/bin/activate`.

## Run tests

```bash
python -m pytest --cov=app --cov-report=term-missing
```

Selenium uses headless Chrome. Start the web application in one terminal, then in another terminal run:

```powershell
$env:RUN_SELENIUM="1"
python -m pytest tests/test_selenium_example.py -v
```

## Design patterns in this project

- **Factory Method:** `patterns/user_factory.py` creates role-specific user objects.
- **Facade:** `patterns/appointment_facade.py` provides one interface for appointment booking.
- **Observer:** `patterns/observer.py` broadcasts notifications to console and database observers.

## API

- `GET /api/doctors`
- `GET /api/appointments`

OpenAPI description: `openapi.yaml`. It can be viewed using https://editor.swagger.io/ by importing the file.

## Git workflow and pull requests

This project is maintained at [shafah555/clinic-appointment-system](https://github.com/shafah555/clinic-appointment-system). Use focused branches and meaningful commits, run the tests, and open a pull request against `main` describing the purpose, changes, and validation. Ask a collaborator who did not author the change to review it before merging.

```bash
git switch main
git pull --ff-only
git switch -c docs/describe-your-change
git add README.md
git commit -m "Document local test workflow"
git push -u origin docs/describe-your-change
```

Open a pull request on GitHub and include the change summary and test results. For the review evidence, get one PR approved and merged, and have a separate PR receive a **Request changes** review; address the feedback in a follow-up commit and request re-review. Keep the actual review and follow-up visible in the PR rather than recording a self-review as evidence. See [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) for the review flow and merge-conflict resolution steps.

## Deploy to Render + Neon

1. Create a PostgreSQL database in Neon.
2. Copy its pooled or direct connection string and keep it private.
3. In Render, create a **Web Service** connected to your GitHub repository.
4. Build command: `pip install -r requirements.txt`
5. Start command: `gunicorn app:app`
6. Add environment variable `DATABASE_URL` with the Neon connection string.
7. Add `SECRET_KEY` with a long random value.
8. Deploy.
9. Initialize the database from Render Shell:

```bash
flask --app app init-db
```

The `init-db` command creates tables and sample doctors. Do not publish database credentials in GitHub.

## Deploy to Vercel

This repository includes `vercel.json` and `api/index.py` as a basic Python serverless entry point. Import the GitHub repository into Vercel and add `DATABASE_URL` and `SECRET_KEY` environment variables. Serverless deployments may need database connection pooling and may have platform/runtime constraints; for this simple assignment, Render + Neon is the recommended deployment route. If Vercel's build fails, use the Render deployment as the primary live demo and document Vercel as an attempted platform rather than claiming success.


## Project report

See `docs/REPORT_GUIDE.md` for the suggested report structure and screenshot checklist.

## Project Overview

CarePoint is a clinic appointment management system.

Main features:
- Doctor directory and specialization search
- Patient registration and login
- Appointment booking and management
- Billing information
- Notification management

The system helps clinics organize their daily appointment activities.
<<<<<<< HEAD
=======
EOF
>>>>>>> 4c9a4a4a324d145cdb530bb18e34bff048289da6

Project Status: Development

Project Status: Development
