# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

OpenMimic ("Feed it JSON. Loot OpenAPI.") is the OpenAPI Example Generator: a Django app that turns example JSON requests/responses into a validated OpenAPI 3.1 YAML document, without the developer hand-writing YAML. Full product spec, phases, and MVP scope/non-goals live in `README.md` — read it before making product decisions.

Currently the repo is still a freshly scaffolded Django 5.2 project (generated via `django-admin startproject`/`startapp`, not yet customized): the `OpenMimic` project and `core` app contain only Django's default boilerplate (empty `models.py`, `views.py`, `admin.py`, `tests.py`; `urls.py` only routes `/admin/`). Development has not yet reached Phase One (Generation Engine) from the README's phase plan.

## Environment setup

- Dependencies are pinned in `requirements.txt` (install into the `venv/` virtualenv with `pip install -r requirements.txt`).
- `SECRET_KEY` and `DEBUG` are read from environment variables via `python-dotenv` (see `OpenMimic/settings.py`), loaded from a local `.env` file. `.env` is gitignored; `.env.example` is the committed template — copy it to `.env` and fill in a real key (generate one with `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`) when setting up a fresh checkout. This is the Django-equivalent of Laravel's `.env`/`.env.example` + `APP_KEY`.
- Git is not yet initialized in this repo (by the user's choice) — `.gitignore` exists and covers `venv/`, `.idea/`, `__pycache__/`, `db.sqlite3`, and `.env`, but nothing has been committed.

## Learning context

The user is building this project to learn Django and is coming from a strong Laravel background. When explaining Django concepts that have a clear Laravel analogue, reference the Laravel equivalent to build intuition (e.g. `urls.py` ~ `routes/web.php`, views ~ controllers, the ORM/models ~ Eloquent, migrations ~ Laravel migrations, `manage.py` ~ `artisan`, `settings.py` ~ `config/*.php`, Django apps ~ Laravel packages/modules, the admin site ~ something like Nova/Filament). Prioritize teaching and explaining *why* over just producing working code.

## Commands

Activate the venv first, or invoke its Python directly: `venv/bin/python manage.py ...`

- Run the dev server: `python manage.py runserver`
- Apply migrations: `python manage.py migrate`
- Create migrations after model changes: `python manage.py makemigrations`
- Run tests (all apps): `python manage.py test`
- Run tests for a single app: `python manage.py test core`
- Run a single test case/method: `python manage.py test core.tests.TestClassName.test_method_name`
- Open the Django shell: `python manage.py shell`
- Create an admin user: `python manage.py createsuperuser`

## Architecture

- `OpenMimic/` — the Django project package: `settings.py` (config), `urls.py` (root URLconf, only `admin/` is registered), `wsgi.py`/`asgi.py` (deployment entry points).
- `core/` — the sole Django app so far, registered in `INSTALLED_APPS` as `core`. This is where Django-facing concerns (models, views, forms, admin registrations) should live: user accounts, projects, and saved operations (per the "Registered User Experience" in the README).
- Database: SQLite (`db.sqlite3` at repo root), configured in `OpenMimic/settings.py`.
- No custom URL routes, models, or views exist yet beyond Django defaults — when adding a new app, remember to register it in `OpenMimic/settings.py: INSTALLED_APPS` and wire its URLs into `OpenMimic/urls.py`.

### Intended separation: Django app vs. domain layer

Per the README's "Technical Structure" section, the OpenAPI generation logic (parsing JSON examples, inferring JSON Schema types, merging multiple examples, building OpenAPI operations/documents, validating against OpenAPI 3.1, serializing to YAML) is meant to be a **framework-independent Python package with no Django imports**, separate from the `core` Django app. Django's job is limited to auth, persistence, forms/views, and YAML preview/download — it should call into the domain layer rather than reimplementing generation logic inline in views/models. This split doesn't exist yet since generation logic hasn't been built (Phase One), but new generation code should be added as a plain Python package (not inside `core/`) so it stays framework-independent and easy to unit test in isolation, per the README's stated rationale.
