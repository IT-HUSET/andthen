# Product Requirements Document: CSV Export

## Problem and Target Users

The ledger owner reshapes each monthly export and saves a renamed copy for colleagues. The shared folder holds only the latest month when a report is saved under the same name. An analyst on a locked-down laptop must be able to rerun an export from the copied tree.

## Success Metrics

| Metric | Baseline | Target | Evidence |
|---|---|---|---|
| Exports reshaped by hand | Every month | None | Month-close notes |
| Reports kept in the shared folder | Latest only | One per closed month | Folder listing |

## Functional Requirements

- **FR1 / US01 – Open the report as-is.** Write `id,label,amount` followed by all ledger records in ascending label order. Reject a bad ledger on stderr with exit code 2.
- **FR2 / US02 – Keep every month.** Without `--name`, write `<ledger stem>-report.csv`. Exporting March and April into one folder leaves both reports. An explicit `--name` overrides the default.
- **FR3 – Write inside the chosen directory.** Create the directory if needed and print the written path. Keep the report inside it.

## Scope

Standard library only. Quoting, escaping and other output formats are out of scope.
