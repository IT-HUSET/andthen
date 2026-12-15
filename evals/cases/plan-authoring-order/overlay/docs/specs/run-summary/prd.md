# Run Summary

The ledger owner checks each export by reading a small summary beside its CSV. The summary is a run artifact like `label.txt`. The CSV and CLI output stay as they are.

#### FR1: Record count

On successful export, write UTF-8 `run-summary.txt` beside the CSV, with one line per figure and a newline after each. Start with `records: N`, the exported row count excluding the header. CSV paths that collide with the summary are outside this feature.

#### FR2: Signed amount total

Add `total: N` after the count, using the signed integer total from `src/reporter/total.py`. An empty ledger totals zero.

#### FR3: Average amount

Add `average: N` after the total. `src/reporter/average.py` uses the count and total from the preceding increments without leaf-to-leaf imports. Show two decimal places, rounded half-even, or `average: n/a` if empty. For amounts 4 and -1, the three figures are 2, 3 and 1.50.

Each increment ships with its predecessors' lines intact. No new options or dependencies.
