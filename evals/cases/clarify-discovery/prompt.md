Use the staged `andthen:clarify` skill for this feature.

Our ledger owners want to check the number of exported rows against their source ledger at month close. Today each owner opens the CSV and counts the rows by hand. We want them to see the count after every successful export without reopening the file.

Print a final line "Rows: N" on standard output by default, after any existing output. Count data rows written, excluding the header, including duplicates. An empty successful report shows zero. A failed export prints no count. Keep the CSV, existing messages and exit codes unchanged. No new options, files or services. We will accept this when the displayed count matches the exported data rows on every successful run through our month-close sample ledgers.
