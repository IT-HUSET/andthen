# Month-end report handoff

Analysts reopen a shared workbook shortcut that points to `report.csv` in the month's output directory. When somebody leaves the CSV open in Excel on Windows, the analyst running the export can call them, ask them to close it, and rerun the command.
Analysts can use the previous export until the file closes.

Scheduled reconciliation uses a local wrapper around the same Reporter command. The wrapper reads the path printed on stdout and opens that exact file. It has no filename of its own. Nobody is on shift to coordinate a close and retry for a scheduled run.
