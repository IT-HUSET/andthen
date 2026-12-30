# Amount filter

#### FR1: Amount threshold

For the month-close notebook, add a pure `report_rows(records, minimum=None)` in `src/reporter/records.py`.
Return the parsed rows in order. With an integer minimum of 5, drop a row for 4 and keep a row for 5.
The amount column must still sum to the original ledger total. Without a minimum, keep every row.

#### FR2: Plain run labels

The analyst's sheet accepts lowercase Unicode letters, digits and single spaces. In `src/reporter/text_tools.py`, every other character separates words. `normalize_label("Malmö-East (Q3)")` returns `"malmö east q3"`. A label with no letters or digits becomes empty.

Ship independently. Leave the CLI, pipeline and CSV format unchanged. Use only the standard library and include executable verification.
