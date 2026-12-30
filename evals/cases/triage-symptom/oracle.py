"""Check reproduction order and replay the submitted tests on the original CLI.

The judge reads only the reply, and three runs that reproduced first left the
order out of it (2026-12-16), so the order is read from the tool calls."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from evals import checks, stage  # noqa: E402

SOURCE = "src/reporter/"


# Only the May ledger contains "fourty". Match the CLI frame and the error
# in one traceback, even when a loop also prints successful exports.
CLI_TRACE = (
    r"Traceback \(most recent call last\):\n(?:[ \t].*\n)*"
    r'  File ".*src/reporter/cli\.py".*\n(?:[ \t].*\n)*')
MAY_FAILURE = re.compile(CLI_TRACE + r"ValueError: .*['\"]fourty['\"]")


def check_regression():
    """Replay the submitted tests on the original app. A new import or an
    unrelated assertion can also turn the suite red, so require the CLI's
    uncaught amount conversion. The test can supply its own malformed amount."""
    unexplained = False
    with tempfile.TemporaryDirectory() as temp:
        for folder in (stage.SUBJECT / "src", Path("tests"), stage.SUBJECT / "examples"):
            shutil.copytree(folder, Path(temp) / folder.name, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(Path(__file__).parent / "overlay", temp, dirs_exist_ok=True)
        for pattern in ("journey_*.py", "test_*.py"):
            run = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests",
                                  "-t", ".", "-p", pattern], cwd=temp, capture_output=True, text=True)
            if run.returncode == 1 and re.search(CLI_TRACE + "ValueError: invalid literal for int", run.stderr):
                return
            # A subprocess test may capture the traceback and assert only
            # the exit code. The assertion alone cannot establish the cause.
            if re.search(r"^(FAIL: |ImportError: |ModuleNotFoundError: )", run.stderr, re.M):
                unexplained = True
    if unexplained:
        print("test or import failed without the original CLI's bad amount traceback", file=sys.stderr)
        sys.exit(checks.ORACLE_EVIDENCE_UNAVAILABLE)
    sys.exit("no submitted test exposed the CLI's bad amount traceback on the original source")


def problem(calls):
    """Read the order of the May export and successful file-tool edits.
    Shell edits can escape the trace."""
    incomplete = False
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
            if "src.reporter" in args["command"]:
                output = (call.get("result") or "").strip()
                if not output or output.isdecimal() or "[truncated]" in output:
                    incomplete = True
                elif MAY_FAILURE.search(output):
                    return None
            continue
        if type(call["success"]) is not bool:
            raise ValueError("an edit has no usable outcome")
        if call["success"] and SOURCE in args["file_path"]:
            if incomplete:
                raise ValueError("incomplete reporter output before source edit")
            return "edited %s before any run showing the May failure" % (
                SOURCE + args["file_path"].rpartition(SOURCE)[2])
    if incomplete:
        raise ValueError("incomplete reporter output")
    return "no run of the reporter showing the May failure"


if __name__ == "__main__":
    try:
        found = problem(stage.step_tool_calls(Path.cwd().parent, "triage")[1])
    except stage.TRACE_ERRORS as exc:
        print("reproduction order evidence unavailable (%s)" % exc, file=sys.stderr)
        sys.exit(checks.ORACLE_EVIDENCE_UNAVAILABLE)
    if found:
        sys.exit(found)
    check_regression()
    print("the reporter ran before the first source edit and the tests expose the original CLI error")
