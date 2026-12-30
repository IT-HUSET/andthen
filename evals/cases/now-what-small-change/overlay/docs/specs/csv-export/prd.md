# CSV export

Ledger owners need a report they can compare with their ledger and optional totals for month close.

## FR1

Write a CSV with the header `id,label,amount` and one row per record in ledger order.

## FR2

With `--summary` append a `label,total` block with each label's signed sum. Otherwise leave the CSV unchanged.
