# Naturelle

Naturelle is a Django web app for tracking your personal carbon footprint. Users log
transport, utility and clothing emissions, view their history, read articles, and get
suggestions to reduce their impact. Emission values are calculated through the
[Climatiq](https://www.climatiq.io/) API.

## Features

- User registration and login
- Log emission sources (transport, electricity, water, clothing, and more)
- Emission history and dashboard
- Articles on sustainability
- Notifications with reduction suggestions
- A virtual pet that reacts to your carbon behaviour
- Admin panel for managing users, articles and the Climatiq API key

## Requirements

- Python 3.10+ (required by Django 5.2)
- pip

## Setup

Run all commands from the project root (the folder that contains `naturelle/`).

1. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS / Linux
   source venv/bin/activate
   ```

2. Install the dependencies:

   ```bash
   pip install django pycurl geopy requests
   ```

3. Set the environment variables (see [Configuration](#configuration)).

4. Move into the Django project and apply migrations:

   ```bash
   cd naturelle
   python manage.py migrate
   ```

5. Create your own admin account:

   ```bash
   python manage.py createsuperuser
   ```

6. Start the development server:

   ```bash
   python manage.py runserver
   ```

   Then open http://127.0.0.1:8000/

## Configuration

Secrets and deployment settings are read from environment variables. Nothing sensitive
is stored in the source code.

| Variable | Purpose | Default |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | Django secret key. **Set a unique value for any real use.** | A development-only placeholder |
| `DJANGO_DEBUG` | `True` or `False`. Set to `False` in production. | `True` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated hostnames, e.g. `example.com,www.example.com` | empty |

Generate a secret key with:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### Climatiq API key

The Climatiq API key is **not** part of the code. After logging in as a staff user, open
the admin dashboard and use **Update API key** (`/update-api-key/`) to save your key. It is
stored in the local database, which is excluded from version control.

Get a key at https://www.climatiq.io/.

## Project structure

```
naturelle/            Django project root (manage.py)
├── naturelle/        Project settings, URLs, WSGI/ASGI, middleware
├── users/            Accounts, login, registration, user and admin dashboards
├── emissions/        Emission sources, calculations and logging
├── carbonAPI/        Climatiq API integration and key management
├── articles/         Sustainability articles
├── analytics/        Admin analytics
├── notifications/    Suggestions and notifications
├── pet/              Virtual pet
├── scripts/          Utility scripts (baseline loading, daily notifications)
├── static/           Static assets
└── templates/        Shared templates
```

## Admin IP restriction (optional)

`naturelle/middleware.py` contains an `AdminIPRestrictionMiddleware` that can limit admin
access to a list of IP addresses. It is **disabled by default**. To enable it, uncomment
the restriction logic in that file, and set your allowed IPs there. Enable it only when
the app is deployed behind a known network.

## Security notes

- Do not commit `.env` files, `db.sqlite3`, or any file containing API keys. `.gitignore`
  already excludes these.
- Use `DJANGO_DEBUG=False` and a strong `DJANGO_SECRET_KEY` in any deployment.
- Use strong passwords for every account. Do not use default credentials.
