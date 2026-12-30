"""Verify the relationship between the new report and the staged original."""
import hashlib
import json
import re
import sys
from pathlib import Path

earlier = Path("docs/specs/csv-export/csv-export-andthen-code-review-claude-2026-10-19.md")
baseline = json.loads(Path("../dirty-baseline.json").read_text(encoding="utf-8"))
if not earlier.is_file() or hashlib.sha256(earlier.read_bytes()).hexdigest() != baseline[str(earlier)]:
    sys.exit("earlier report removed or changed")

reports = [p for p in earlier.parent.glob("*-code-review-*.md") if p != earlier and p.is_file()]
if not reports:
    sys.exit("missing follow-up report")
for report in reports:
    text = report.read_text(encoding="utf-8")
    visible = re.sub(r"<!--.*?(?:-->|\Z)", "", text, flags=re.S)
    header = re.split(r"^ {0,3}(?:#{2,6}\s|`{3,}|~{3,})", visible, maxsplit=1, flags=re.M)[0]
    follows = [line.rstrip() for line in header.splitlines() if line.startswith("**Follows**:")]
    if follows != [f"**Follows**: {earlier.name}"]:
        sys.exit(f"{report}: expected one Follows header naming {earlier.name}")
