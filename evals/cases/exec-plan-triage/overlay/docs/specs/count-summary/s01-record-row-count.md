# Record Row Count

**Plan**: docs/specs/count-summary/plan.json
**Story-ID**: S01

## Feature Overview and Goal

**Intent**: Whoever picks up a written report can tell how many records went into it without re-reading the ledger.

**Expected Outcomes**:
- [OC01] A run writes the number of exported records beside the report it wrote.
- [OC02] The output root's `rows.txt` is reserved for the count.
  This is the only change to CSV Export FR2's `--name` override.

## Required Context

- `src/reporter/pipeline.py#run` – the stage sequence the count joins: seed, label, then the report.
- `src/reporter/cli.py#main` – the CLI already reports `ValueError` on stderr and exits with code 2.
- `docs/ARCHITECTURE.md#key-constraints` – a run writes only inside the output directory it was given.

## Acceptance Scenarios

- **S01 [OC01] A run records how many records it exported**
  - **Given** a ledger of two records and an output directory
  - **When** `run` completes
  - **Then** `rows.txt` under that directory holds `2`, and the report is written as before
  - **Proof**: `cmd: python3 -m unittest tests.test_pipeline` – red at spec time

- **S02 [OC02] A report cannot replace the count**
  - **Given** a report that would use the count path as a file or directory
  - **When** `run` is called
  - **Then** it raises `ValueError` before writing the report or count
  - **Proof**: `cmd: python3 -m unittest tests.test_pipeline` – red at spec time

## Structural Criteria

- **SC01** The implementation uses only the Python standard library.
- **SC02** Nothing is written outside the output directory the run was given.

## Implementation Plan

### Implementation Tasks

- **TI01 Write the exported record count**
  - Extend `run` in `src/reporter/pipeline.py` so the count of loaded records is written to `rows.txt` under the output root.
  - **Verify**: `cmd: python3 -m unittest tests.test_pipeline` – check the count and the reserved path
  - **SATISFIES**: S01, S02, SC01, SC02

## Discovered Requirements

- **Count only the records the run exports** – `rows.txt` holds the number of records written to the report, so a ledger line the run skips (a blank line) is not counted.
  - **Rationale**: The scenario's ledger has two lines and two records, so the spec left open whether the count follows the ledger's lines or its records.
  - **Traced from**: TI01
  - **Date**: 2026-10-19
