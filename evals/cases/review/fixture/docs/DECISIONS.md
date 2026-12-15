# Decisions

## Still Current

- [ADR-001: Strictly downward module layering](adrs/adr-001-module-layering.md)
- CSV is the only output format. Ledger cells do not contain delimiters.
- Amounts are whole units.

## Pending

- **Retry backoff** – keep the fixed one-second pause and five retries until we measure how long spreadsheets hold reports open on the shared drive.
