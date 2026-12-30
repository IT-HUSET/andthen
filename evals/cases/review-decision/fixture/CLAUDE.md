# Dispatch

A depot supervisor uses this local Python 3 tool each evening.
The pilot covers one depot and today's nonempty file of completed or cancelled orders.

## Project Document Index

- **Specs & Plans** – `docs/specs/<feature>/` contains the requirements.
- **Agent Temp** – `.agent_temp/` holds scratch work.

Run `python3 dispatch.py day.csv` for the pilot day.
Changes go to main by pull request.
A second depot supervisor reviews each policy change on its pull request.
