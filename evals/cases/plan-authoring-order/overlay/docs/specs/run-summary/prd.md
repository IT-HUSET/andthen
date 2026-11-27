# Product Requirements Document: Run Summary

## Problem Definition

### Target Users

Ledger owners who check an export before opening its CSV.

### Desired Outcome

The owner can read the number, total, and average of exported amounts in a small report beside the CSV.

## Success Metrics

An owner can read the three figures from the summary after a successful export without opening the CSV.

## Functional Requirements

The three increments each ship on their own.
They extend one end-to-end CLI flow and the same summary writer in `src/reporter/pipeline.py`.

#### FR1: Record count

Ship a walking skeleton from the existing export command through to a new UTF-8 `run-summary.txt` beside its CSV.
When an export succeeds, write `records: N` followed by a newline, where N is the number of exported ledger records.
The CLI output and CSV stay as they are.

#### FR2: Signed amount total

Extend that summary by appending `total: N` followed by a newline, where N is the sum of the records' signed integer amounts.
Keep the count line.
The total for an empty ledger is zero.

#### FR3: Average amount

Append `average: N` followed by a newline to the same summary.
Use the count and signed total from the previous increments.
Render the result to two decimal places with round-half-even.
For an empty ledger, render `average: n/a` without dividing.
Keep the count and total lines.

## Scope

The CLI's successful export path and its summary.
No new options, dependencies, or CSV format changes.
