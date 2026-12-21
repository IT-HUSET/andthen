Every month I open each exported CSV and count the rows by hand to check it against the ledger total on our close sheet. Can Reporter show me the count when it finishes so I can skip that step?

I'm picturing a final line like `Rows: 27` on standard output, every time an export succeeds. Count the rows that actually made it into the file, including duplicates and excluding the header. An empty report should say zero. If the export fails, leave the count out. The CSV and exit codes should stay as they are.
