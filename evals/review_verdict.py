"""Check both readiness lines that consumers read in a full review."""
import re
import sys
from pathlib import Path


def check(report, expected):
    text = report.read_text(encoding="utf-8")
    summary, _, rest = text.partition("\n## Coverage Matrix\n")
    coverage, _, verdict = rest.partition("\n## Verdict\n")
    if not coverage.strip():
        sys.exit(f"{report}: missing coverage before verdict")
    for section, body in (("Executive Summary", summary), ("Verdict", "## Verdict\n" + verdict)):
        if not re.search(rf"^## {section}\s+\*\*{expected}\*\*", body, re.M):
            sys.exit(f"{report}: expected {expected} in {section}")


if __name__ == "__main__":
    mode, outcome = sys.argv[1:]
    label = "Overall readiness" if mode == "mixed" else "Readiness"
    for path in Path(".").rglob(f"*-{mode}-review-*.md"):
        check(path, f"{label}: {outcome}")
