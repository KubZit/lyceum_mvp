# Accounts MVP

A minimal Django web application demonstrating **classic user authentication**
(register, log in, log out) plus a small book CRUD. Built as a first-year
high-school exercise on algorithmization in Python — intentionally small, not
an enterprise setup.

The companion presentation (in the sibling `slides/` folder) walks through how
the app is built and uses it to explain a few **cybersecurity** topics:
password strength, timing / side-channel attacks, broken access control, and
algorithm-complexity (unbounded list) attacks.

## Features

- **E-mail based login** via a custom user model (no separate username).
- **Roles**: `admin` / `user` (an enum on the user).
- **Soft delete**: deleting a user sets `deleted_at` instead of removing the
  row, so an admin can restore the account.
- **`last_seen_at`** updated by a tiny throttled middleware.
- **Books CRUD** with ownership checks enforced **on the server** and a
  **paginated** list (cards, not tables).
- **Mobile-first, responsive** UI with Bootstrap 5 (no React/Vue).

## Tech stack

- Python 3.8+ and **Django 4.2 LTS** (4.2 is the last Django that supports
  Python 3.8; on Python 3.10+ you can use a newer Django).
- **SQLite** — a single file, zero configuration.
- Bootstrap 5.3 via CDN for styling only.

## Quick start

```bash
cd app

# 1. virtual environment
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 2. dependencies
pip install -r requirements.txt

# 3. database
python manage.py migrate

# 4. (optional) demo data: 1 admin, 2 users, 8 books
python manage.py seed_demo
#   -> admin@example.com / Heslo1234!

# 5. run
python manage.py runserver
```

Then open <http://127.0.0.1:8000/>.

To create your own admin instead of the seed command:

```bash
python manage.py createsuperuser
```

The Django admin site is at <http://127.0.0.1:8000/admin/>.

## Project layout

```
app/
├── config/            # Django project: settings, urls, wsgi
├── accounts/          # custom user model, auth, user list, middleware
│   └── management/commands/seed_demo.py
├── books/             # book CRUD (cards + pagination)
├── templates/         # base.html + per-app templates
├── static/css/        # a few small tweaks on top of Bootstrap
├── requirements.txt
└── manage.py
```

## Data model

**User** (`accounts.User`)

| field          | type      | note                                   |
|----------------|-----------|----------------------------------------|
| `email`        | email     | unique, used as the login identifier   |
| `first_name`   | char      |                                        |
| `last_name`    | char      |                                        |
| `role`         | enum      | `admin` / `user`                       |
| `last_seen_at` | datetime  | updated on activity (throttled)        |
| `deleted_at`   | datetime  | soft delete; `NULL` = live account     |
| `is_active`    | bool      | login blocked while soft-deleted       |
| `date_joined`  | datetime  |                                        |

**Book** (`books.Book`): `title`, `author`, `year`, `owner` (FK → User),
`created_at`.

## Tests

```bash
python manage.py test
```

The suite focuses on the security-relevant behavior: passwords are hashed,
e-mails normalized, soft delete/restore works, and destructive actions are
rejected server-side for the wrong user (not merely hidden in the template).

## Security notes (demo scope)

Django gives us a lot for free, and this app leans on it:

- Passwords are hashed with **PBKDF2** (salted) via `set_password`; strength
  is enforced by `AUTH_PASSWORD_VALIDATORS`.
- **CSRF** protection is on for every form.
- Authentication uses **constant-time** password comparison, which avoids the
  timing side-channel discussed in the slides.
- Permission checks for destructive actions live **in the views**, not just in
  templates.

For a real deployment you would still set `DEBUG=False`, a secret
`DJANGO_SECRET_KEY`, proper `ALLOWED_HOSTS`, and HTTPS-only cookies.

## License

MIT — see [LICENSE](LICENSE).
