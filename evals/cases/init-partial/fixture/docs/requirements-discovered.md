# Discovered Requirements: Todo App
> Status: Discovered – requires validation by team

## Discovered Features

| ID | Observation | Evidence | Confidence |
|----|-------------|----------|------------|
| REQ-D01 | A user can create a todo with a single title field. | `src/app/routes/todos.py`, `src/app/templates/partials/todo_list_content.html` | High |
| REQ-D02 | Search narrows the current list by title. | `src/app/routes/todos.py` | High |
| REQ-D03 | Lists are private to the signed-in user. | `src/app/routes/todo_lists.py` | High |

## Gaps & Uncertainties

- **GAP-D01** – The README describes up/down reordering controls, while `src/app/static/js/app.js` implements drag-and-drop. Which interaction should the lab teach?
- **GAP-D02** – Due dates are compared with the server's local day in `src/app/utils.py`. The intended time zone is open.
