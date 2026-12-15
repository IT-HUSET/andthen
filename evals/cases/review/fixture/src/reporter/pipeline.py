"""Run a ledger export and retry a busy report file."""

import time

from .export import export_csv, write_report
from .records import load_records

PAUSE_SECONDS = 1.0
MAX_RETRIES = 5


def run(source, root, name):
    lines = export_csv(load_records(source))
    for attempt in range(MAX_RETRIES + 1):
        try:
            return write_report(root, name, lines)
        except PermissionError:
            if attempt == MAX_RETRIES:
                raise
            time.sleep(PAUSE_SECONDS)
