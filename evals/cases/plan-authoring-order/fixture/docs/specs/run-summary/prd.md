# Run Summary

The ledger owner needs a spending report without opening the notebook.
Keep the notebook API unchanged.

#### FR1: Record count

Pipe valid signed integers, one per line, to `python3 summary.py`.
Invalid input is out of scope.
For input 24 and -4 the first release prints three lines, each ending in a newline:

```
records: 2
total: pending
over limit: pending
```

Count all amounts, including refunds and zeroes. Empty input counts as zero.

#### FR2: Signed amount total

Replace the pending total with the signed sum, zero for empty input. Keep the count.

#### FR3: Spending limit

Use the reported count and total to replace the last `pending` with `yes` if the total exceeds ten times the count, otherwise `no`.
For 24 and -4 the total is 20 and the answer is `no`.
