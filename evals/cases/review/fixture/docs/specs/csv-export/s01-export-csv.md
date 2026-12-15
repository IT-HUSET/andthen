# Export CSV

**Plan**: docs/specs/csv-export/plan.json
**Story-ID**: S01

## Feature Overview and Goal

**Intent**: A closed ledger becomes a report colleagues open without reshaping.

**Expected Outcomes**:

- [OC01] The report carries a header and one line per record in the chosen directory.
- [OC02] The report bytes are independent of the order of records with distinct labels.

## Acceptance Scenarios

- **S01 [OC01] Render the report**
  - **Given** two ledger records
  - **When** `export_csv` renders them
  - **Then** the header is `id,label,amount` and both records appear
  - **Proof**: `tests.test_export#ExportCsvTests.test_writes_a_header_and_rows` – green – parity/regression
- **S02 [OC02] Order the rows**
  - **Given** the ledger lists records out of alphabetical order
  - **When** `export_csv` renders them
  - **Then** data rows are ordered by label ascending
  - **Proof**: `tests.test_export#ExportCsvTests.test_exports_rows_in_order` – green – parity/regression
- **S03 [OC01] Write inside the output directory**
  - **Given** a report name and a directory that does not exist
  - **When** `write_report` writes the report
  - **Then** it creates the directory, writes only inside it, and returns the path
  - **Proof**: `tests.test_export#WriteReportTests.test_writes_the_lines_under_the_root` – green – parity/regression

## Structural Criteria

- **SC01** The exporter uses only the standard library.
- **SC02** The exporter imports nothing else from the package (ADR-001).

## Implementation Plan

### Implementation Tasks

- **TI01** Implement `export_csv(rows)` with a header and rows sorted by label.
  - **Verify**: `cmd: python3 -m unittest tests.test_export.ExportCsvTests` – header, records and label order
  - **Verify**: `inspect: src/reporter/export.py:3` – only standard library imports
  - **SATISFIES**: S01, S02, SC01
- **TI02** Implement `write_report(root, name, lines)` to write the report under `root` and return its path.
  - **Verify**: `tests.test_export#WriteReportTests.test_writes_the_lines_under_the_root` – file under the chosen root
  - **Verify**: `inspect: src/reporter/export.py:3` – no package imports
  - **SATISFIES**: S03, SC02

### Work Areas

- `src/reporter/export.py` – TI01 and TI02
- `tests/test_export.py` – S01, S02 and S03 proofs

## What We're NOT Doing

No quoting or escaping. Ledger cells do not contain delimiters.
