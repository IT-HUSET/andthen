def load_records(lines):
    """Return non-empty ledger lines in order."""
    return [line for line in lines if line.strip()]
