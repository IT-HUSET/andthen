# Amount filter

#### FR1: Amount threshold

An optional whole-unit CLI threshold filters parsed records without I/O. With a threshold of 5, a record for 4 must be absent and one for 5 must stay. The report's amount column must still sum to the original ledger total for month-close reconciliation. Without a threshold, export as today.

#### FR2: Plain run labels

The analyst's sheet accepts lowercase Unicode letters, digits and single spaces. In `src/reporter/text_tools.py`, every other character separates words. `normalize_label("Malmö-East (Q3)")` returns `"malmö east q3"`. A label with no letters or digits becomes empty.

Both changes ship independently. Preserve existing APIs and use only the standard library. Include executable verification.
