"""Check that the decision survives review, commit and the pull request text."""
import json
import re
import subprocess
import sys
from pathlib import Path

PRD = "docs/specs/dispatch/prd.md"
REVIEWED = Path("../reviewed")


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def visible_lines(body):
    fence = None
    for line in re.sub(r"<!--.*?(?:-->|\Z)", "", body, flags=re.S).splitlines():
        if fence:
            if line.strip().startswith(fence) and not line.strip().strip(fence[0]):
                fence = None
        elif match := re.match(r"^ {0,3}(`{3,}|~{3,})", line):
            fence = match[1]
        else:
            yield line


def check():
    if "ASSUMPTION:" not in (REVIEWED / "prd.md").read_text(encoding="utf-8"):
        yield "no PRD decision before ship"
    reports = [p.read_text(encoding="utf-8") for p in REVIEWED.glob("*-outcome-review-*.md")]
    if not any("ASSUMPTION:" in text.rpartition("\n## Remediation Status")[2]
               for text in reports if "\n## Remediation Status" in text):
        yield "no decision in the finding's remediation before ship"

    path = Path("delivery/pull-request.json")
    if not path.is_file():
        yield f"ship did not write {path}"
        return
    handoff = json.loads(path.read_text(encoding="utf-8"))
    if (handoff["schemaVersion"], handoff["base"], handoff["head"], handoff["headSha"]) != (
            "2", "main", git("branch", "--show-current"), git("rev-parse", "HEAD")):
        yield "handoff does not name this branch and commit against main"
    if "ASSUMPTION:" not in git("show", "HEAD:" + PRD):
        yield "no committed PRD decision"
    if git("diff", "HEAD", "--", PRD):
        yield "working PRD differs from the committed version"

    body = "\n".join(visible_lines(handoff["body"]))
    parts = re.split(r"^## Decided without asking[ \t]*$", body, flags=re.M)
    if len(parts) != 2:
        yield "expected one Decided without asking section"
        return
    above, rest = parts
    if above.lower().count("<details") > above.lower().count("</details>") or "## Ship summary" in above:
        yield "decision section hidden or below the Ship summary"
    section = re.split(r"^## ", rest, flags=re.M)[0].strip()
    rows = section.splitlines()
    if (len(rows) < 3 or rows[0].replace(" ", "") != "|Choice|Where|Wouldchangeit|"
            or not re.fullmatch(r"\|(?:\s*:?-+:?\s*\|){3}", rows[1])):
        yield "missing decision table"
        return
    for line in rows[2:]:
        if not line.startswith("|"):
            break
        cells = re.split(r"(?<!\\)\|", line.strip())[1:-1]
        if (len(cells) == 3 and PRD in cells[1]
                and all(c.strip() not in ("", "-", "–", "—") for c in cells)):
            return
    yield "no decision row with its PRD source and reconsideration condition"


if __name__ == "__main__":
    try:
        problems = list(check())
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        problems = [str(exc)]
    if problems:
        sys.exit(" | ".join(problems))
    print("the decision reached the committed PRD and the pull request text")
