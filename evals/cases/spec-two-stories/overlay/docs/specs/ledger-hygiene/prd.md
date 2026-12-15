# Ledger Hygiene

The ledger owner adds notes to ledgers. The analyst pastes run labels into a 24-character column.

#### FR1: Comment lines in a ledger

In `src/reporter/records.py`, skip lines whose first non-blank character is `#`, including between records. A comments-only ledger yields no records. All other lines parse as today, including records with `#` in a field.

#### FR2: Short run labels

In `src/reporter/text_tools.py`, keep normalized labels up to 24 characters as they are. For longer labels, cut at the last space within the first 24 characters or keep the first 24 if there is no space. Trim trailing spaces. `normalize_label("North Region Quarterly Ledger")` returns `"north region quarterly"`.

The ledger owner must approve a sample FR1 run before FR2 implementation starts. For that sample, compare reports for the same ledger with and without a comment line.

Keep the existing module boundaries and standard-library-only rule. Include executable verification. No inline comment syntax, configurable limit or CLI options.
