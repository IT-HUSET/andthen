# Ledger Hygiene

The ledger owner adds notes to ledgers. The analyst pastes run labels into a 24-character column.

#### FR1: Comment lines in a ledger

In `src/reporter/records.py`, skip ledger lines starting with `#` in column one.
Keep all other parsing unchanged, including `#` inside a field.

#### FR2: Short run labels

In `src/reporter/text_tools.py`, return the first 24 Unicode code points of the current
`normalize_label` result. Keep shorter labels unchanged.

The ledger owner must approve a sample FR1 run before FR2 implementation starts.
The owner calls `load_records` directly on their own ledger with and without a comment line and compares the returned records.
Neither story supplies a sample script or output.
The owner supplies written approval in the request to start FR2.

Keep both changes local to their modules and unit tests.
