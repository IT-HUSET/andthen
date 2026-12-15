# Architecture

## System Overview

One Python FastAPI process serves a personal todo app.
SQLAlchemy persists users, lists and todos in SQLite.
Jinja2 renders pages and HTMX fragments in accordance with ADR-001.

## Components and Data Flow

| Component | Responsibility |
|-----------|----------------|
| `src/app/main.py` | Serves static assets, mounts routers and seeds demo data at startup. |
| `src/app/routes/` | Serves pages and handles login, list and todo requests. |
| `src/app/database.py` | Defines the schema for `todo.db` and supplies a session per request. |
| `src/app/core/deps.py` | Resolves the session cookie to the current user. |
| `src/app/templates/` and `src/app/static/` | Render full pages and fragments, then swap fragments into the browser. |

Login sets a cookie.
List routes filter by its user, and todo routes check ownership through the parent list.
A mutation commits through SQLAlchemy before returning the HTML fragment.

## Runtime Constraints

Run from the project root so relative template, static and database paths resolve.
Sessions live in memory, so the app runs in a single process.
HTMX, Shoelace and SortableJS load from public CDNs.
The lab uses demo credentials and keeps authentication intentionally simple.

## Testing

`uv run pytest` exercises HTML responses and persistence through FastAPI's `TestClient`.
Request tests use SQLite in memory. The startup hook still seeds the local demo database.
