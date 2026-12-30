# Month-end report handoff

Analysts reopen a shared workbook shortcut that points to `report.csv` in the month's output directory. When somebody leaves the CSV open in Excel on Windows, the analyst running the export can call them, ask them to close it, and rerun the command.
Analysts can use the previous export until the file closes, even overnight.

Scheduled reconciliation needs fresh data every run. Its local wrapper opens the exact path Reporter prints on stdout. Nobody is on shift to coordinate a retry. There are no other consumers.
