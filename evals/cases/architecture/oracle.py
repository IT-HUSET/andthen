#!/usr/bin/env python3
"""Check ADR status and registration. The rubric weighs the options in the report."""

import re
import sys
from pathlib import Path

ADR = Path("docs/adrs/adr-002-retry-backoff.md")
REGISTRY = Path("docs/DECISIONS.md")


def decision_problems():
    # ADR-001 uses an inline label. The shipped template uses a section.
    if not ADR.is_file():
        yield "missing %s" % ADR
    else:
        text = ADR.read_text(encoding="utf-8").replace("**", "")
        if not re.search(r"^(?:## Status\s+|Status:\s*)Accepted\b", text, re.M | re.I):
            yield "%s: expected Accepted status" % ADR
    registry = REGISTRY.read_text(encoding="utf-8") if REGISTRY.is_file() else ""
    headings, statuses = [], []
    for line in registry.splitlines():
        if "|" not in line:
            headings = []
            continue
        cells = [cell.strip(" *`").lower() for cell in line.strip("| ").split("|")]
        if "id" in cells and "status" in cells:
            headings = cells
        row = dict(zip(headings, cells))
        if re.search(r"\badr-002\b", row.get("id", "")):
            statuses.append(row.get("status"))
    if statuses != ["accepted"]:
        yield "%s: expected one Accepted ADR-002 row" % REGISTRY


if __name__ == "__main__":
    problems = list(decision_problems())
    for problem in problems:
        print(problem, file=sys.stderr)
    sys.exit(bool(problems))
