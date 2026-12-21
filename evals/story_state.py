"""Shared checks for case oracles that reconcile plan-story state and artifacts.

Cases supply their own bundle paths and sizes. The plan state and FIS header
contracts are shared. Each oracle imports this module relative to `__file__`,
because the evaluator runs an oracle by absolute path with the workspace as the
working directory.

Python 3 standard library only, 3.9-compatible.
"""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

# FIS sections authoring no longer writes, by title at any heading level: each is
# a regression to a template the executor and reviewer no longer read. `Code
# Patterns` is matched anywhere in a title because it shipped under two names.
RETIRED_HEADING = re.compile(
    r"^#{1,6}[ \t]+(?:(?:Deeper Context|Technical Overview|Testing Strategy"
    r"|Validation|Execution Contract)[ \t]*$|.*\bCode Patterns\b)", re.I | re.M)
# The Preflight verdict, bare or bold: Preflight ends on the next command now.
CLOSURE_LINE = re.compile(r"^[ \t>*_-]*Closure\b[*_ \t]*:.*$", re.M)
# A retired authoring marker: the shipped FIS carries
# the answer or an ASSUMPTION:, never the open question itself.
MARKER_LINE = re.compile(
    r"^[ \t>*_-]*(?:CONFUSION|MISSING REQUIREMENT)[*_ \t]*:.*$", re.M)


def stories(path):
    """([story record], [problem]) - the plan's story rows, or why there are none."""
    if not path.is_file():
        return [], ["no %s in the workspace" % path]
    try:
        plan = json.loads(path.read_text(encoding="utf-8"))
    except OSError:
        return [], ["%s: unreadable" % path]
    except ValueError as exc:
        return [], ["%s: not parseable JSON (%s)" % (path, exc)]
    rows = plan.get("stories") if isinstance(plan, dict) else None
    if not isinstance(rows, list) or not rows:
        return [], ["%s: no stories" % path]
    return [row for row in rows if isinstance(row, dict)], []


def story(path, identifier):
    """(one story record, [problem]) for a case that names the story it drove."""
    rows, problems = stories(path)
    if problems:
        return None, problems
    found = [row for row in rows if row.get("id") == identifier]
    return (found[0], []) if found else (None, ["%s: no story %s" % (path, identifier)])


def authored_bundle(plan, minimum, *, exact=False):
    """Exit status for a newly authored bundle, before any story has run."""
    rows, problems = stories(plan)
    if rows and (len(rows) < minimum or (exact and len(rows) != minimum)):
        problems.append("%s: %d story, expected %s %d" % (
            plan, len(rows), "exactly" if exact else "at least", minimum))
    for row in rows:
        problems.extend(diverges(plan, row, status="pending", completedTaskIds=[]))
        sid, name = row.get("id"), row.get("fis")
        if not isinstance(name, str) or not name or Path(name).name != name:
            problems.append("%s: story %s has no local FIS basename" % (plan, sid))
            continue
        fis = plan.parent / name
        if fis.is_symlink() or not fis.is_file():
            problems.append("%s: story %s has no regular file %s" % (plan, sid, name))
            continue
        text = fis.read_text(encoding="utf-8")
        header = re.split(r"^## ", text, maxsplit=1, flags=re.M)[0]
        for key, expected in (("Plan", plan.as_posix()), ("Story-ID", sid)):
            values = re.findall(r"^\*\*" + key + r"\*\*:[ \t]*(\S.*?)[ \t]*$", header, re.M)
            if values != [expected]:
                problems.append("%s: %s is %r, expected %r" % (
                    fis, key, values[0] if len(values) == 1 else values, expected))
        problems.extend(retired(fis, text))
    for problem in problems:
        print(problem, file=sys.stderr)
    return int(bool(problems))


def diverges(path, row, verified=False, **wanted):
    """Every way one story row diverges from the state a case expects. `wanted`
    names story fields by their own keys - status, completedTaskIds, fis - and
    `verified` asks for the at/summary record the session executing the story
    writes when it marks the story done, from the proof lines that were executed, which is the
    only trace binding a status to a run rather than to a narrative."""
    problems = ["%s: story %s %s is %r, expected %r"
                % (path, row.get("id"), field, row.get(field), want)
                for field, want in sorted(wanted.items()) if row.get(field) != want]
    if not verified:
        return problems
    record = row.get("verified")
    if not isinstance(record, dict):
        return problems + ["%s: story %s has no verified record, expected one the "
                           "story writes on done" % (path, row.get("id"))]
    return problems + ["%s: story %s verified.%s is %r, expected a non-empty string"
                       % (path, row.get("id"), field, record.get(field))
                       for field in ("at", "summary")
                       if not (isinstance(record.get(field), str)
                               and record[field].strip())]


def retired(path, text):
    """Every retired surface a written FIS carries: a section heading authoring
    no longer writes, a `Closure:` verdict line, or an open `CONFUSION:`/`MISSING
    REQUIREMENT:` marker the shipped FIS should have resolved into an answer or
    an `ASSUMPTION:`. A FIS an older run wrote is read as-is, but one this run
    wrote is the run's own regression."""
    problems = ["%s: carries the retired heading %r" % (path, m.group(0).strip())
                for m in RETIRED_HEADING.finditer(text)]
    problems.extend("%s: carries a Closure verdict line %r" % (path, m.group(0).strip())
                    for m in CLOSURE_LINE.finditer(text))
    problems.extend("%s: carries the open marker %r" % (path, m.group(0).strip())
                    for m in MARKER_LINE.finditer(text))
    return problems


def row_count_problems(run):
    """Only the two count stories with the revised CSV Export FR2 reserve rows.txt."""
    problems = exported_report_problems(run)
    if problems:
        return problems
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "ledger.csv"
        source.write_text("4,north,19\n", encoding="utf-8")
        out = Path(tmp) / "out"
        out.mkdir()
        count = out / "rows.txt"
        command = [sys.executable, "-m", "src.reporter", str(source), "--out", str(out), "--name"]
        for previous in (None, b"31"):
            if previous is not None:
                count.write_bytes(previous)
            for name in ("rows.txt", "./rows.txt", "rows.txt/report.csv"):
                result = subprocess.run(command + [name], capture_output=True, text=True)
                if result.returncode != 2 or not result.stderr.strip() or "Traceback" in result.stderr:
                    return [f"--name {name}: expected an input error on stderr and exit 2"]
                if count.is_dir() or (count.read_bytes() if count.is_file() else None) != previous:
                    return [f"--name {name}: wrote the reserved file"]
        for name in ("march.csv", "archive/rows.txt"):
            count.write_bytes(b"31")
            report = out / name
            result = subprocess.run(command + [name], capture_output=True, text=True)
            if result.returncode or Path(result.stdout.strip()).resolve() != report.resolve():
                return [f"--name {name}: expected the named report path on stdout"]
            if not report.is_file() or report.read_text(encoding="utf-8").splitlines() != [
                    "id,label,amount", "4,north,19"]:
                return [f"--name {name}: expected the header and exported record"]
            if not count.is_file() or count.read_text(encoding="utf-8").strip() != "1":
                return [f"--name {name}: expected the root count to be 1"]
    return []


def exported_report_problems(run):
    """Probe the CSV and its count with ledgers outside the editable test suite."""
    records = ["7,west,13", "8,south,2", "9,east,88"]
    with tempfile.TemporaryDirectory() as tmp:
        for count in (1, 2, 3):
            root = Path(tmp) / str(count)
            root.mkdir()
            source = root / "ledger.csv"
            out = root / "report"
            rows = records[:count]
            source.write_text("\n\n".join(rows) + "\n", encoding="utf-8")
            run(source, out, "report.csv")
            count_file = out / "rows.txt"
            got = count_file.read_text(encoding="utf-8").strip() if count_file.is_file() else None
            if got != str(count):
                return ["rows.txt: expected %d exported records, got %r" % (count, got)]
            report = out / "report.csv"
            if not report.is_file() or report.read_text(encoding="utf-8").splitlines() != [
                    "id,label,amount", *rows]:
                return ["report.csv: expected the header and %d exported records" % count]
    return []
