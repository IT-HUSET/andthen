# Decisions
> Status: Discovered – requires validation by team

## Current ADRs

| ID | Title | Status | Scope |
|----|-------|--------|-------|

None found. The scan lists no `docs/adrs/` folder or decision records.

## Superseded

| Prior decision | Inferred replacement | Evidence |
|----------------|----------------------|----------|
| Up/down buttons for reordering | Drag-and-drop | The README lists buttons, but `src/app/static/js/app.js` uses SortableJS. Confirm which is intended. |

## Still Current

- **Rendering** – FastAPI routes render HTML and HTMX fragments. Evidence is in `src/app/routes/` and `src/app/templates/`.
- **Schema** – The app creates SQLite tables on startup. Evidence is in `src/app/database.py`.
