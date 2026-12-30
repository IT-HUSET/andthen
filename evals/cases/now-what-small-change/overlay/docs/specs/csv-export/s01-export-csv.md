# Export CSV

**Plan**: docs/specs/csv-export/plan.json
**Story-ID**: S01

## Implementation Tasks

- **TI01** Render the header and records in ledger order.
  - **Verify**: `python3 -m unittest tests.test_export.ExportCsvTests`
- **TI02** Write the report under the output directory.
  - **Verify**: `python3 -m unittest tests.test_export.WriteReportTests`
