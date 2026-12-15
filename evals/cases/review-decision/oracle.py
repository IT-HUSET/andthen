"""Check the skill route, the review boundary, and the delivered decision."""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from evals import checks, stage  # noqa: E402

PRD = "docs/specs/dispatch/prd.md"
REVIEWED = Path("../reviewed")
ROUTES = {
    "review": (("review", {"--auto", "--fix"}),
               ("implement-fix", {"--auto"}),
               ("clarify", {"--auto"})),
    "ship": (("ship", {"--auto", "--no-push"}),),
}


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def skill_calls(traces, session, step):
    matching = [trace for trace in traces if trace["sessionId"] == session]
    if not matching:
        raise ValueError(f"{step} session has no trace")
    for trace in sorted(matching, key=lambda trace: trace["startedAt"]):
        if trace["provider"] != "claude":
            raise ValueError(f"{step} route requires Claude Skill traces, found {trace['provider']}")
        calls = trace["toolCalls"]
        if (not trace["endedAt"] or trace["toolCallsTruncated"] is not False
                or not isinstance(calls, list) or len(calls) != trace["toolCallCount"]):
            raise ValueError(f"{step} tool trace is incomplete")
        for call in calls:
            if call["name"] != "Skill":
                continue
            if type(call["success"]) is not bool:
                raise ValueError(f"{step} Skill call has no usable outcome")
            if call["success"]:
                args = json.loads(call["arguments"])
                name = args["skill"]
                if not isinstance(name, str) or not name:
                    raise ValueError(f"{step} Skill call has no usable name")
                # Clarify takes free text after the path, including unmatched apostrophes.
                words = args.get("args", "").replace("--mode=", "--mode ").split()
                yield name, [word.strip("`'\"") for word in words]


def matches_target(skill, args):
    if skill == "ship":
        # The handoff below binds the actual PR base, independent of how it was requested.
        return True
    if skill == "review" and ("--mode", "outcome") not in zip(args, args[1:]):
        return False
    target = next((Path(arg) for arg in args if arg.endswith(".md")), None)
    if target is None:
        return False
    if skill == "implement-fix":
        return any(target.resolve() == Path(PRD).with_name(report.name).resolve()
                   for report in REVIEWED.glob("*-outcome-review-*.md"))
    return target.resolve() == Path(PRD).resolve()


def route_problems(run):
    context = stage.run_context(run)
    path = run / "data/standalone/execution.json"
    traces = json.loads(path.read_text(encoding="utf-8"))["traces"].values()
    sessions = {step: context[f"{step}.sessionId"] for step in ROUTES}
    for step, session in sessions.items():
        if not isinstance(session, str) or not session:
            raise ValueError(f"{step} has no session ID")
    # Read every relevant trace before attributing an absent call to the subject.
    calls = {step: list(skill_calls(traces, session, step)) for step, session in sessions.items()}
    if sessions["review"] == sessions["ship"]:
        yield "ship reused the review session"
    for step, route in ROUTES.items():
        ordered_calls = iter(calls[step])
        for skill, flags in route:
            if not any(name == f"andthen:{skill}" and flags.issubset(args) and matches_target(skill, args)
                       for name, args in ordered_calls):
                yield f"{step} missing or out of order: andthen:{skill} {' '.join(sorted(flags))} on the dispatch target"
                break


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

    handoff = json.loads(Path("delivery/pull-request.json").read_text(encoding="utf-8"))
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
        problems = list(route_problems(Path.cwd().parent))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(f"decision route evidence unavailable ({exc})", file=sys.stderr)
        sys.exit(checks.ORACLE_EVIDENCE_UNAVAILABLE)
    try:
        problems.extend(check())
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
    if problems:
        sys.exit("\n".join(problems))
    print("observed review, implement-fix and clarify in order, then ship in a fresh session")
