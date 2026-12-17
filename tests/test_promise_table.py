#!/usr/bin/env python3
"""The Proof column of `docs/TESTING-STRATEGY.md` § Promises and Their Proof names
the eval criterion a cut is measured on. Nothing else reads that table, so a
renamed criterion or a retired case would leave a row pointing at nothing while
it still reads as proof. Every backticked name there but the two status words
resolves to a criterion id or a case under `evals/cases/`.

Both directions: the scan fires on a renamed id and a retired case, stays silent
on a status word and a matching case pattern, and the live table is clean."""
import fnmatch
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STRATEGY = ROOT / "docs" / "TESTING-STRATEGY.md"
CASES = ROOT / "evals" / "cases"
HEADING = "## Promises and Their Proof"
# The words the section defines for a promise with no proof of its own.
STATUS = ("unverified", "prompted", "holds either way")
PROOF_HEADER = "Proof"


def proof_names(text):
    """(line number, name) for every backticked name in the section's Proof
    column, status words left out. The column is the one the table's header
    calls Proof, and `\\|` stays inside its cell."""
    found, inside, column = [], False, None
    for lineno, line in enumerate(text.splitlines(), 1):
        if line.startswith("## "):
            inside, column = line.strip() == HEADING, None
            continue
        if not inside or not line.lstrip().startswith("|"):
            continue
        cells = [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
        if column is None:
            column = cells.index(PROOF_HEADER) if PROOF_HEADER in cells else None
        elif len(cells) > column:
            found.extend((lineno, name) for name in re.findall(r"`([^`]+)`", cells[column])
                         if name not in STATUS)
    return found


def known_names(cases_dir=CASES):
    """Every case name and every rubric criterion id under `cases_dir`."""
    names = set()
    for case in sorted(p for p in cases_dir.iterdir() if p.is_dir()):
        names.add(case.name)
        rubric = case / "rubric.json"
        if rubric.is_file():
            criteria = json.loads(rubric.read_text(encoding="utf-8")).get("criteria", [])
            names.update(c["id"] for c in criteria)
    return names


def unresolved(text, known):
    """The Proof-column names no case or criterion answers to. A name holding
    `*` is a case pattern and needs one match."""
    return [(lineno, name) for lineno, name in proof_names(text)
            if not fnmatch.filter(known, name)]


class PromiseTableTest(unittest.TestCase):
    KNOWN = {"clarify-brief", "now-what-active-plan", "BRIEF_ASKS_BEFORE_WRITING"}

    def table(self, proof):
        return ("%s\n\n| Promise | `plugin/README.md` | Proof |\n|---|---|---|\n"
                "| An interview confirms before it writes | § clarify | %s |\n"
                "\n## Live GitHub Check\n\n| Target | Mode | `NOT_IN_THE_SECTION` |\n"
                % (HEADING, proof))

    def test_a_renamed_criterion_or_retired_case_fires(self):
        for proof, missing in (
                ("`BRIEF_ASKS_FIRST`", "BRIEF_ASKS_FIRST"),
                ("`BRIEF_ASKS_BEFORE_WRITING`; the `clarify-short` oracle", "clarify-short"),
                ("the `spec-*` cases' allowed-path checks", "spec-*")):
            with self.subTest(proof=proof):
                self.assertEqual([(5, missing)], unresolved(self.table(proof), self.KNOWN))

    def test_resolving_names_and_status_words_stay_silent(self):
        for proof in ("`BRIEF_ASKS_BEFORE_WRITING`", "`unverified`",
                      "`prompted`: `BRIEF_ASKS_BEFORE_WRITING`",
                      "the `now-what-*` cases; a declined start `unverified`"):
            with self.subTest(proof=proof):
                self.assertEqual([], unresolved(self.table(proof), self.KNOWN))

    def test_the_proof_column_is_found_by_its_header(self):
        """A column added before Proof, or an escaped pipe in an earlier cell,
        must not move the scan onto another cell."""
        text = ("%s\n\n| Promise | Since | `plugin/README.md` | Proof |\n|---|---|---|---|\n"
                "| Confirms `a \\| b` first | `1.6.0` | § clarify | `BRIEF_ASKS_FIRST` |\n"
                % HEADING)
        self.assertEqual([(5, "BRIEF_ASKS_FIRST")], unresolved(text, self.KNOWN))

    def test_the_live_table_resolves(self):
        text = STRATEGY.read_text(encoding="utf-8")
        # A scan that finds no names would pass on a table it cannot read.
        self.assertGreater(len(proof_names(text)), 20)
        self.assertEqual([], unresolved(text, known_names()))


if __name__ == "__main__":
    unittest.main()
