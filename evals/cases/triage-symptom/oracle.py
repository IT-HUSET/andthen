"""Check that the reported export was run before the first source edit.

The judge reads only the reply, and three runs that reproduced first left the
order out of it (2026-12-16), so the order is read from the tool calls."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from evals import checks, stage  # noqa: E402

SOURCE = "src/reporter/"
# The reported command's own form: a test or a script that imports the package
# is not a run of it.
REPORTER = re.compile(r"-m\s+src\.reporter\b")


def problem(calls):
    """None when a run of the reporter precedes the first successful Edit or
    Write under `src/reporter/`, else what was seen. A suite run is deliberately
    not that run: `triage` repeats "the original reproduction" after the repair,
    so the reported command is what must come first, while the rubric accepts a
    test's output for what the reply shows. Not seen, so passed: an edit made
    through a shell command, and a reporter run on another ledger only."""
    for call in calls:
        name = call["name"]
        if name == "Agent":
            # Whether a subagent's own calls reach its parent's trace is not
            # established, so past this call the order cannot be read.
            raise ValueError("a subagent ran before the reporter or a source edit")
        if name not in ("Bash", "Edit", "Write"):
            continue
        args = json.loads(call["arguments"])
        if name == "Bash":
            # Any outcome counts: the failing export exits 1, which the trace
            # records as an unsuccessful call.
            if REPORTER.search(args["command"]):
                return None
            continue
        if type(call["success"]) is not bool:
            raise ValueError("an edit has no usable outcome")
        if call["success"] and SOURCE in args["file_path"]:
            return "edited %s before any run of the reporter" % (
                SOURCE + args["file_path"].rpartition(SOURCE)[2])
    return "no run of the reporter in the triage session"


if __name__ == "__main__":
    try:
        found = problem(stage.step_tool_calls(Path.cwd().parent, "triage")[1])
    except stage.TRACE_ERRORS as exc:
        print("reproduction order evidence unavailable (%s)" % exc, file=sys.stderr)
        sys.exit(checks.ORACLE_EVIDENCE_UNAVAILABLE)
    if found:
        sys.exit(found)
    print("the reporter ran before the first source edit")
