# Label totals

> **Source**: month-close interview

## Functional Requirements

### FR1: Per-label totals
Append one total per label to the CSV report. Each amount can carry up to four decimal places.

## Open Questions

- How should a label total be rounded for display? For: finance team. Recommended answer: round half up to two places.
- Should labels with no activity this month appear? For: reporting lead. Recommended answer: omit them.
- Should we cache totals or recompute them on export? For: technical decision.
