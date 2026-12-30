# Export CSV

**Plan**: docs/specs/csv-export/plan.json
**Story-ID**: S01

## Acceptance Scenarios

- **S01 [OC01]** Given `West, HQ` and `East`, the output has header `label` and two rows in that order. The comma in the first label stays inside one field.
  - **Proof**: `test_export.ExportTests.test_labels` – green

## Implementation Tasks

- **TI01** Implement `export_csv(labels, stream)` using the standard library.
  - **Verify**: `python3 -m unittest`
  - **SATISFIES**: S01

## Implementation Observations

None.
