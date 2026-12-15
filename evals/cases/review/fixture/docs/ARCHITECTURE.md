# Architecture

The command line calls the pipeline, which reads records and retries writes while the shared report is open in a spreadsheet.

## Key Constraints

- Imports point down from `cli` to `pipeline` to the leaf modules `records` and `export` (ADR-001).
- Reject a bad or missing ledger on stderr with exit code 2 and no traceback.
- Keep writes inside the supplied output directory.
