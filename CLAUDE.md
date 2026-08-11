# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

OpenMimic ("Feed it JSON. Loot OpenAPI.") is the OpenAPI Example Generator: a Django app that turns example JSON requests/responses into a validated OpenAPI 3.1 YAML document, without the developer hand-writing YAML. Full product spec, phases, and MVP scope/non-goals live in `README.md` — read it before making product decisions.

**Phase One (Generation Engine) is complete** — see `openapi_engine/` below. The Django side is still a freshly scaffolded Django 5.2 project (generated via `django-admin startproject`/`startapp`, not yet customized): the `OpenMimic` project and `core` app contain only Django's default boilerplate (empty `models.py`, `views.py`, `admin.py`, `tests.py`; `urls.py` only routes `/admin/`). Phase Two (Anonymous Generator: guided interface + views calling into the engine) has not started.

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

### `openapi_engine/` — the framework-independent domain layer

Per the README's "Technical Structure" section, all OpenAPI generation logic lives in `openapi_engine/`, a **plain Python package with no Django imports** — it must stay importable and testable without `DJANGO_SETTINGS_MODULE` ever being set. Django's job (once Phase Two starts) is limited to auth, persistence, forms/views, and YAML preview/download — views should call into this package rather than reimplementing generation logic inline. Six modules, each building on the last:

- `schema_inference.py` — `infer_schema(value)`: turns one decoded JSON value into a JSON Schema dict (type detection, email/date-time format sniffing, recursion into objects/arrays).
- `schema_merging.py` — `merge_schemas(schemas)`: reconciles schemas from multiple observations of the same value. This is where OpenAPI 3.1 nullability (`"type": ["string", "null"]`, replacing 3.0's `nullable: true`) and required-vs-optional get decided. `schema_inference` depends on this (array items are merged across all elements, not just inferred from the first).
- `operation_building.py` — `build_parameter`, `build_request_body`, `build_response`, `build_operation`: assembles an OpenAPI Operation Object from examples. Notably, an operation has no method or path of its own — those are only assigned when it's filed into a document.
- `document_assembly.py` — `build_document`, `add_operation`, `add_security_scheme`, `build_bearer_security_scheme`, `build_api_key_security_scheme`: wires operations and security scheme definitions into a full document. All functions here return a new document rather than mutating the input.
- `validation.py` — `validate_document(document)`: wraps the third-party `openapi-spec-validator` package (rather than hand-rolling a validator against the multi-hundred-page spec) and returns a plain list of human-readable error strings.
- `yaml_serialization.py` — `serialize_to_yaml(document)`: dict → YAML text via PyYAML, with settings chosen deliberately (`sort_keys=False` to preserve construction order, and PyYAML's default quoting of numeric-looking string keys like `"201"` verified to survive round-tripping rather than assumed).

Tests live in `openapi_engine/tests/` and run standalone, no Django involved:
```
venv/bin/python -m unittest discover -s openapi_engine -p "test_*.py" -v
```
