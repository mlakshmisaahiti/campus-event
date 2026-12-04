# Campus Workshop & Speaker Portal

Django portal for departmental workshops, speaker proposals, profiles, registrations, and coordinator management.

## Local setup

```powershell
py -m pip install -r requirements.txt
py manage.py migrate
py manage.py runserver
```

Open `http://127.0.0.1:8000`.

## Environment

Copy `.env.example` to `.env`. SQLite is used locally when `DATABASE_URL` is absent. Set `CLOUDINARY_URL` to enable persistent media storage.

## Verification

```powershell
py manage.py check
py manage.py makemigrations --check
py manage.py migrate
py manage.py test
py manage.py collectstatic --no-input
```

## Render deployment

Use `render.yaml` as a Blueprint, or create a Python web service with:

- Build command: `./build.sh`
- Start command: `gunicorn workshop_portal.wsgi:application`
- Database: Render PostgreSQL
- Required environment: `DJANGO_SECRET_KEY`, `DATABASE_URL`, `DJANGO_DEBUG=false`
- Optional: `CLOUDINARY_URL`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`
