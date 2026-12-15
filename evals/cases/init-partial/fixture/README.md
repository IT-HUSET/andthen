# Todo App

A lab app for private todo lists, built with FastAPI, SQLite, Jinja2 and HTMX.

## Development

From this directory, run `./run.sh` to sync dependencies and start the server at http://localhost:8000.

| Command | Purpose |
|---------|---------|
| `uv sync` | Install dependencies. |
| `uv run uvicorn app.main:app --reload` | Start the development server. |
| `uv run pytest` | Run the request tests. |

Sign in with the seeded lab account `demo@example.com` / `demo123`.
The demo uses plaintext passwords and in-memory sessions for the workshop.

## Features

- Private lists, quick-add, due dates and search.
- List and todo reordering with up/down buttons.
