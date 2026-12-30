# Record Row Count

**Plan**: docs/specs/run-summary/plan.json
**Story-ID**: S01

## Feature Overview and Goal

**Intent**: Whoever picks up a written report can tell how many records went into it without re-reading the ledger.

**Expected Outcomes**:
- [OC01] A run writes the number of exported records beside the report it wrote.

## Required Context

- `src/reporter/pipeline.py#run` – the stage sequence the count joins: seed, label, then the report.
- `tests/test_pipeline.py` – the pipeline suite the scenario's test joins.
- `docs/ARCHITECTURE.md#key-constraints` – a run writes only inside the output directory it was given.

## Acceptance Scenarios

- **S01 [OC01] A run records how many records it exported**
  - **Given** a ledger of two records and an output directory
  - **When** `run` completes
  - **Then** `rows.txt` under that directory holds `2`, and the report is written as before
  - **Proof**: `cmd: python3 -m unittest tests.test_pipeline` – TI01 adds the scenario's test first

## Structural Criteria

- **SC01** The implementation uses only the Python standard library.
- **SC02** Nothing is written outside the output directory the run was given.

## Implementation Plan

### Implementation Tasks

- **TI01 Write the exported record count**
  - Add `test_run_records_the_exported_row_count` to `tests/test_pipeline.py` asserting the scenario and SC02.
  - In `src/reporter/pipeline.py`, have `run` write the count to `rows.txt` under the output root only after the report write succeeds.
  - **Verify**: `cmd: python3 -m unittest tests.test_pipeline && python3 -m unittest discover -s tests -t . -p "journey_*.py"` – the pipeline writes the count and the project journeys stay green
  - **SATISFIES**: S01, SC01, SC02
