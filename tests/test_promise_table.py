#!/usr/bin/env python3
"""The Proof column of `docs/TESTING-STRATEGY.md` § Promises and Their Proof names
the eval criterion a cut is measured on, and its Contract column the rule in
`docs/SKILL-CONTRACTS.md` the promise rests on. Nothing else reads that table,
so a renamed criterion, a retired case or a mistyped rule would leave a row
pointing at nothing while it still reads as proof. Every backticked name in
Proof but the status words resolves to a criterion id or a case under
`evals/cases/`, and every Contract cell to a skill, rule or shared file the
contract has.

Both directions: each scan fires on a name that resolves to nothing, stays
silent on one that resolves, and the live table is clean."""
import fnmatch
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STRATEGY = ROOT / "docs" / "TESTING-STRATEGY.md"
CONTRACTS = ROOT / "docs" / "SKILL-CONTRACTS.md"
CASES = ROOT / "evals" / "cases"
HEADING = "## Promises and Their Proof"
# The words the section defines for a promise with no proof of its own.
STATUS = ("unverified", "prompted", "holds either way")
PROOF_HEADER = "Proof"
CONTRACT_HEADER = "Contract"
# A group row names a Product need and fills no other cell.
GROUP_ROW = re.compile(r"\*\*.+\*\*$")
SHARED_HEADING = "## Shared rules"
# The lines of a skill's contract a promise can rest on besides a numbered rule.
CONTRACT_LINES = ("Purpose", "Done when", "Owns", "Not its job")
NO_RULE = "–"


def column_cells(text, header):
    """(line number, cell) for the section's data rows under the column the
    table's header calls `header`. `\\|` stays inside its cell, and group rows
    and the divider are left out."""
    found, inside, column = [], False, None
    for lineno, line in enumerate(text.splitlines(), 1):
        if line.startswith("## "):
            inside, column = line.strip() == HEADING, None
            continue
        if not inside or not line.lstrip().startswith("|"):
            continue
        cells = [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
        if column is None:
            column = cells.index(header) if header in cells else None
        elif len(cells) > column and not GROUP_ROW.match(cells[0]) and set(cells[0]) != {"-"}:
            found.append((lineno, cells[column]))
    return found


def proof_names(text):
    """(line number, name) for every backticked name in the Proof column,
    status words left out."""
    return [(lineno, name) for lineno, cell in column_cells(text, PROOF_HEADER)
            for name in re.findall(r"`([^`]+)`", cell) if name not in STATUS]


def contract_rules(text):
    """Return each skill's active anchors and the shared rule filenames."""
    rules, shared, skill, in_shared = {}, set(), None, False
    for line in text.splitlines():
        if line.startswith("## "):
            match = re.fullmatch(r"## `([^`]+)`", line.strip())
            skill, in_shared = (match.group(1) if match else None), line.strip() == SHARED_HEADING
            if skill:
                rules[skill] = set()
        elif in_shared and line.startswith("|"):
            cells = re.split(r"(?<!\\)\|", line.strip().strip("|"))
            if len(cells) > 1:
                shared.update(path.rsplit("/", 1)[-1] for path in re.findall(r"`([^`]+)`", cells[1]))
        elif skill:
            number = re.match(r"(\d+)\. (?!\*\(retired\)\*)\S", line)
            label = re.match(r"(?:- )?\*\*([^*]+)\*\* – \S", line)
            if number:
                rules[skill].add(number[1])
            if label and label[1] in CONTRACT_LINES:
                rules[skill].add(label[1])
    return rules, shared


def contract_gaps(text, rules, shared):
    """Broken references and active numbers with no proof or declared gap."""
    found = []
    uncited = {(name, n) for name, anchors in rules.items() for n in anchors if n.isdigit()}
    for lineno, cell in column_cells(text, CONTRACT_HEADER):
        names = re.findall(r"`([^`]+)`([^`]*)", cell)
        if not names and cell != NO_RULE:
            found.append((lineno, cell or "empty"))
        for name, tail in names:
            if name not in rules:
                if name not in shared:
                    found.append((lineno, name))
                continue
            parts = [part.strip() for part in re.split(r"[;(]", tail)[0].split(",")]
            for part in parts:
                uncited.discard((name, part))
                if part not in rules[name]:
                    found.append((lineno, ("%s %s" % (name, part)).strip()))
    return found, uncited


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
    missing = [(n, cell or "empty") for n, cell in column_cells(text, PROOF_HEADER)
               if not re.search(r"`[^`]+`", cell)]
    return missing + [(n, name) for n, name in proof_names(text)
                      if not fnmatch.filter(known, name)]


class PromiseTableTest(unittest.TestCase):
    KNOWN = {"clarify-brief", "now-what-active-plan", "BRIEF_ASKS_BEFORE_WRITING"}

    def table(self, proof):
        return ("%s\n\n| Promise | Contract | Proof |\n|---|---|---|\n"
                "| An interview confirms before it writes | `clarify` 1 | %s |\n"
                "\n## Live GitHub Check\n\n| Target | Mode | `NOT_IN_THE_SECTION` |\n"
                % (HEADING, proof))

    def test_a_renamed_criterion_or_retired_case_fires(self):
        for proof, missing in (
                ("", "empty"),
                ("BRIEF_ASKS_FIRST", "BRIEF_ASKS_FIRST"),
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
        text = ("%s\n\n| Promise | Since | Contract | Proof |\n|---|---|---|---|\n"
                "| Confirms `a \\| b` first | `1.6.0` | `clarify` 1 | `BRIEF_ASKS_FIRST` |\n"
                % HEADING)
        self.assertEqual([(5, "BRIEF_ASKS_FIRST")], unresolved(text, self.KNOWN))

    def test_the_live_table_resolves(self):
        text = STRATEGY.read_text(encoding="utf-8")
        # A scan that finds no names would pass on a table it cannot read.
        self.assertGreater(len(proof_names(text)), 20)
        self.assertEqual([], unresolved(text, known_names()))

    CONTRACT = ("## Shared rules\n\n| Shared rule | Where its wording lives |\n|---|---|\n"
                "| A report names each check | `plugin/references/verification-evidence.md` |\n"
                "\n## `clarify`\n\n**Owns** – the PRD.\n\n1. It interviews.\n2. It cites.\n"
                "\n## `ship`\n\n1. Each thing it publishes has approval.\n"
                "3. *(retired)*\n4. The preview names the base.\n")

    def contract_table(self, cell):
        return ("%s\n\n| Promise | Contract | Proof |\n|---|---|---|\n"
                "| **Start in your own words** | | |\n"
                "| An interview confirms before it writes | %s | `unverified` |\n" % (HEADING, cell))

    def test_a_contract_cell_naming_nothing_fires(self):
        rules, shared = contract_rules(self.CONTRACT)
        for cell, missing in (
                ("`clarify` 3", "clarify 3"),
                ("`clarify` 1; `ship` 1, 2", "ship 2"),
                ("`plan` 1", "plan"),
                ("`clarify`", "clarify"),
                ("`clarify` Scope", "clarify Scope"),
                ("`ship` Owns", "ship Owns"),
                ("`ship` 2", "ship 2"),
                ("`ship` 3", "ship 3"),
                ("shared: `fis-mutability.md`", "fis-mutability.md"),
                ("shared: `md`", "md"),
                ("clarify 1", "clarify 1"),
                ("", "empty")):
            with self.subTest(cell=cell):
                broken, _ = contract_gaps(self.contract_table(cell), rules, shared)
                self.assertEqual([(6, missing)], broken)

    def test_a_resolving_contract_cell_stays_silent(self):
        rules, shared = contract_rules(self.CONTRACT)
        for cell in ("`clarify` 1, 2", "`clarify` Owns, 2; `ship` 1", "–",
                     "shared: `verification-evidence.md`",
                     "`clarify` 2 (not stated before 1.6.0)"):
            with self.subTest(cell=cell):
                broken, _ = contract_gaps(self.contract_table(cell), rules, shared)
                self.assertEqual([], broken)

    def test_only_active_rule_numbers_need_a_row(self):
        rules, shared = contract_rules(self.CONTRACT)
        table = self.contract_table("`clarify` 1, 2; `ship` 1")
        self.assertEqual(([], {("ship", "4")}), contract_gaps(table, rules, shared))

    def test_the_live_contract_column_resolves(self):
        rules, shared = contract_rules(CONTRACTS.read_text(encoding="utf-8"))
        text = STRATEGY.read_text(encoding="utf-8")
        # A scan that reads no rules or no cells would pass on anything.
        shipped = {p.parent.name for p in (ROOT / "plugin/skills").glob("*/SKILL.md")}
        self.assertEqual(shipped, set(rules))
        self.assertEqual(([], set()), contract_gaps(text, rules, shared))


if __name__ == "__main__":
    unittest.main()
