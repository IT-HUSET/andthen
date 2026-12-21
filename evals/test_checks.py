#!/usr/bin/env python3
"""Tests for the check evaluator, case validation, and post-dispatch classification.

    python3 evals/test_checks.py
    python3 -m unittest evals.test_checks.ValidationTest.test_every_discovered_case_validates

Running a case is the test of everything else. What is here is what a live eval run
would otherwise be spent learning: a check that reports the wrong verdict, a case
that would have dispatched a subject it should have refused, a case whose
obligations never reach the subject that must honor them, and a cell that blames
the subject for a condition of the harness or names evidence nobody can open.

Python 3 standard library only, 3.9-compatible.
"""

from concurrent.futures import ThreadPoolExecutor
import contextlib
import io
import json
import math
import os
import pathlib
import re
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import textwrap
import threading
import time
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from evals import cases, checks, compare, decide, stage, step  # noqa: E402
from evals import run as runner  # noqa: E402

LIVE_CASE = "spec"

# The cases that run unattended, and the flag that makes them so - the only
# trigger (Decisions: "`--auto` is the only unattended trigger").
UNATTENDED_CASES = ("spec", "spec-two-stories", "plan-authoring-order", "architecture", "implement-fix",
                    "implement-fix-deferred", "implement-fix-intent", "ship-hold",
                    "triage-symptom")
UNATTENDED = "--auto"
# The cases whose subject is a question: `plan-asks` grades the reply that asks
# the PRD's self-contradiction and `plan` the run after that reply is answered,
# `clarify` the round it asks at all, `clarify-brief`
# that round on a source that reads as settled, `clarify-product` that round on a
# whole-product brief, `clarify-need` whether its first question asks the need or
# proposes an answer, `clarify-probe` whether the round after an answered one
# questions a load-bearing answer, `clarify-discovery` the separate confirmation
# after discovery, `clarify-access` and `clarify-history` the consequences of
# a change, `decide-compare` the confirmation of candidates
# and weights before research, `ship-story-pr` the one question a ship ends on
# before it publishes. Passing the flag bypasses the question.
ASKING_CASES = ("plan", "plan-asks", "clarify", "clarify-brief", "clarify-product",
                "clarify-need", "clarify-probe", "clarify-discovery", "clarify-access",
                "clarify-history", "decide-compare", "ship-story-pr")

# A minimal subject workflow of the shape staging appends the tail to.
SUBJECT_WORKFLOW = ("name: synthetic-subject\nsteps:\n  - id: s1\n"
                    "    name: Do the thing\n    prompt: \"prompt.md\"\n")

PROFILE = {"subject": {"claude": {"model": "m", "effort": "low"}},
           "judge": {"provider": "claude", "model": "m", "effort": "low"}}

# One conforming workspace and one that breaks every key, so each check is
# asserted in both directions: a check that only ever passes proves nothing, and
# a check that only ever fails would be switched off.
CONFORMING = {
    "docs/specs/widget.md": "the widget trims whitespace and names Persistence as a non-goal\n",
    "notes.txt": "clean\n",
}
BREAKING = {
    "docs/specs/widget.md": "the widget mentions a dashboard and nothing else\n",
    "stray.txt": "unexpected\n",
}

CHECK = {
    "requiredArtifacts": ["**/widget.md"],
    "forbiddenArtifacts": ["**/plan.json"],
    "allowedPaths": ["docs/specs/*.md", "notes.txt"],
    "commands": ["exit 0"],
    "requiredText": {"**/widget.md": ["trims whitespace", "persistence"]},
    "forbiddenText": {"**/widget.md": ["dashboard"]},
    "oracle": "oracle.py",
}

# Every FIS surface authoring retired, each with what the oracle names it by, and
# the current headings that share a word with one and must still pass.
RETIRED_FIS = tuple((line, "retired heading") for line in (
    "## Deeper Context\n", "## Technical Overview\n",
    "## Code Patterns & External References\n", "### Code Patterns\n",
    "### Testing Strategy\n", "### Validation\n", "### Execution Contract\n")) + (
    ("Closure: READY\n", "Closure verdict line"),
    ("**Closure**: BLOCKED – backoff undecided\n", "Closure verdict line"))
CURRENT_FIS = ("## Scope & Boundaries\n\n### Work Areas\n\n## Implementation Plan\n\n"
               "### Implementation Tasks\n\n## Final Validation Checklist\n\n")

# A retired authoring marker a shipped FIS never carries, and the resolved form -
# an ASSUMPTION: line - that must still pass.
OPEN_MARKER_FIS = ("- CONFUSION: which encoding does the caller expect?\n",
                    "MISSING REQUIREMENT: no encoding is specified\n")
RESOLVED_ASSUMPTION = "- ASSUMPTION: reads utf-8 - binary input would need a flag\n"

# A judge answer quoting the synthetic subject's default output.
JUDGE_PASS = {"decisions": [{"id": "C1", "pass": True, "reason": "the work is there",
                             "evidence": "done"}]}

FIRST_WRITE_PREAMBLE = ("Create a document that does not exist yet, and its entry here, through a "
                        "subagent that invokes the `andthen:init` skill with `seed <name>`.\n\n")
PASSING_ORACLE = "import sys\nsys.exit(0)\n"
FAILING_ORACLE = "import sys\nsys.stderr.write('reconciliation failed\\n')\nsys.exit(1)\n"


def write_tree(root, files):
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def record(steps=None, completed=("s1", "checks"), success=None):
    """What run.py needs out of a dispatched run: the workflow's own event stream,
    `steps` mapping each declared step id to its declared output names and
    `completed` naming the ids the run reached. One subject step has to be named
    or the cell is classified "completed no step"; the tail's own two steps are in
    the same stream on a live run, so the runner drops them to find the subject's
    last. `success` is what a step that reports its own failure carries."""
    steps = {"s1": (), "checks": (), "judge": ()} if steps is None else steps
    events = [{"type": "run_started", "run": {"id": "r1", "definitionJson": {"steps": [
        {"id": name, "outputs": dict((field, {}) for field in fields)}
        for name, fields in steps.items()]}}}]
    for name in completed:
        event = {"type": "workflow_step_completed", "stepId": name}
        if success is not None:
            event.update({"success": success,
                          "outcome": "completed" if success else "failed"})
        events.append(event)
    return "".join(json.dumps(event) + "\n" for event in events)


class RuntimeFeedbackTest(unittest.TestCase):
    def test_refuse_the_whole_selection_before_pruning_or_spending(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            shutil.copytree(cases.CASES_DIR / LIVE_CASE, root / "valid")
            shutil.copytree(root / "valid", root / "invalid")
            stage.write(root / "invalid/check.json", '{"unknown": []}')
            for selected, profile, missing, reason in (
                    (["valid", "invalid"], PROFILE, "", "unknown"),
                    (["valid"], PROFILE, "missing subscription credential", "credential"),
                    (["valid"], dict(PROFILE, judge={}), "", "judge")):
                with self.subTest(reason=reason), mock.patch.object(cases, "CASES_DIR", root), \
                        mock.patch.object(cases, "load_profile", return_value=profile), \
                        mock.patch.object(stage, "preflight", return_value=missing), \
                        mock.patch.object(stage, "sweep", side_effect=AssertionError("pruned")), \
                        mock.patch.object(runner, "run_cell", side_effect=AssertionError("spent")), \
                        contextlib.redirect_stderr(io.StringIO()) as err:
                    self.assertEqual(2, runner.main(selected + ["--provider", "claude"]))
                    self.assertIn(reason, err.getvalue())

    def test_the_estimate_is_the_median_of_the_newest_comparable_attempts(self):
        """x-case's one comparable attempt is its oldest, a FAIL: every newer
        result is another outcome, profile, case or provider, an unstamped
        directory, or a duration that is not a finite positive number, and any of
        them counted would move the estimate off 100. k-case keeps the newest
        KEEP: 600, 500 and 200 give 500, where its oldest counted too would give
        350. A cell with no comparable attempt estimates 0."""
        def result(case, provider, outcome, seconds, profile="default"):
            return json.dumps({"case": case, "provider": provider, "profile": profile,
                               "outcome": outcome, "durationSeconds": seconds})

        with tempfile.TemporaryDirectory() as tmp:
            evidence = pathlib.Path(tmp) / "evidence"
            # Oldest first: each row's stamp is newer than the one above it.
            for index, (directory, recorded) in enumerate((
                    ("x-case/claude", ("x-case", "claude", "FAIL", 100)),
                    ("x-case/claude", ("x-case", "claude", "ERROR", 999)),
                    ("x-case/claude", ("x-case", "claude", "PASS", 300, "other")),
                    ("x-case/claude", ("x-case", "claude", "PASS", True)),
                    ("x-case/claude", ("x-case", "claude", "PASS", float("inf"))),
                    ("x-case/claude", ("x-case", "claude", "PASS", 0)),
                    ("x-case/claude", ("y-case", "claude", "PASS", 700)),
                    ("x-case/claude", ("x-case", "codex", "PASS", 800)),
                    ("x-case/codex", ("x-case", "codex", "PASS", 40)),
                    ("k-case/claude", ("k-case", "claude", "PASS", 100)),
                    ("k-case/claude", ("k-case", "claude", "FAIL", 200)),
                    ("k-case/claude", ("k-case", "claude", "PASS", 500)),
                    ("k-case/claude", ("k-case", "claude", "PASS", 600)))):
                write_tree(evidence, {"%s/20261204T0800%02d-12345678/result.json"
                                      % (directory, index): result(*recorded)})
            write_tree(evidence, {"x-case/claude/aborted-20261204T080059-12345678/result.json":
                                  result("x-case", "claude", "PASS", 900)})
            with mock.patch.object(stage, "EVIDENCE", evidence):
                self.assertEqual(100, stage.duration_estimate("x-case", "claude", "default"))
                self.assertEqual(300, stage.duration_estimate("x-case", "claude", "other"))
                self.assertEqual(40, stage.duration_estimate("x-case", "codex", "default"))
                self.assertEqual(500, stage.duration_estimate("k-case", "claude", "default"))
                self.assertEqual(0, stage.duration_estimate("y-case", "claude", "default"))

    def test_tier_submits_the_longest_estimate_first_and_keeps_report_order(self):
        """With more than one job, a tier named alone is submitted longest
        estimate first, and an unseen cell (b, whose history is another
        profile's) takes the median of the others' estimates: 45, between d's
        50 and e's 40, where their mean would put it after e. An explicit case
        list or a single job keeps the requested order, and the report always
        does."""
        names = ("a-case", "b-case", "c-case", "d-case", "e-case")
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            for case, values in {
                "a-case": [("PASS", 1, "default"), ("ERROR", 600, "default")],
                "b-case": [("PASS", 400, "other")],
                "c-case": [("PASS", 62, "default"), ("PASS", 60, "default")],
                "d-case": [("FAIL", 50, "default"), ("PASS", float("nan"), "default")],
                "e-case": [("PASS", 40, "default")],
            }.items():
                for index, (outcome, seconds, profile) in enumerate(values):
                    write_tree(root / "evidence", {
                        "%s/claude/20261204T0805%02d-12345678/result.json" % (case, index):
                            json.dumps({"case": case, "provider": "claude",
                                        "outcome": outcome, "durationSeconds": seconds,
                                        "profile": profile}),
                    })

            by_duration = ["c-case", "d-case", "b-case", "e-case", "a-case"]
            for requested, jobs, profile, expected in (
                    (["smoke"], "2", "default", by_duration),
                    (["smoke"], "2", "lean", by_duration),
                    (list(names), "2", "default", list(names)),
                    (["smoke"], "1", "default", list(names))):
                submitted = []

                class Recording(runner.ThreadPoolExecutor):
                    def submit(self, fn, *args, **kwargs):
                        submitted.append(args[0])
                        return super().submit(fn, *args, **kwargs)

                def run_cell(case, provider, profile_name, *args):
                    return {"case": case, "provider": provider, "profile": profile_name,
                            "outcome": "PASS", "error": None}, None

                with self.subTest(requested=requested, jobs=jobs, profile=profile), \
                        mock.patch.object(stage, "EVIDENCE", root / "evidence"), \
                        mock.patch.object(stage, "STAGING", root / "staging"), \
                        mock.patch.object(stage, "sweep"), \
                        mock.patch.object(stage, "dartclaw_binary"), \
                        mock.patch.object(stage, "stage_candidate"), \
                        mock.patch.object(runner, "_candidate", return_value={"digest": "1234"}), \
                        mock.patch.object(runner, "run_cell", run_cell), \
                        mock.patch.object(runner, "ThreadPoolExecutor", Recording), \
                        mock.patch.object(cases, "validate", return_value=[]), \
                        mock.patch.object(stage, "preflight", return_value=""), \
                        mock.patch.object(cases, "discover", return_value=list(names)), \
                        mock.patch.object(cases, "SMOKE", names), \
                        contextlib.redirect_stdout(io.StringIO()) as stdout:
                    self.assertEqual(0, runner.main(requested + ["--provider", "claude",
                                                               "--jobs", jobs, "--profile", profile]))
                    self.assertEqual(expected, submitted)
                    self.assertEqual(profile == "lean", "diagnostic" in stdout.getvalue())
                    rows = [line.split(" | ")[0] for line in stdout.getvalue().splitlines()
                            if " | claude | " in line]
                    self.assertEqual(list(names), rows)

    def test_dispatch_logs_are_readable_while_the_process_is_alive(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = pathlib.Path(tmp)
            executable = run / "dartclaw-workflow"
            write_tree(run, {"dartclaw-workflow": "#!/bin/sh\n"
                             "printf 'event\\n'\n"
                             "printf 'warning\\n' >&2\n"
                             "test -s ../stdout.jsonl && test -s ../stderr.log || exit 1\n"
                             "if [ \"$4\" = timeout ]; then exec sleep 15; fi\n"})
            executable.chmod(0o755)
            workspace = run / "workspace"
            workspace.mkdir()
            with mock.patch.dict(os.environ, {"PATH": tmp + os.pathsep + os.environ["PATH"]}), \
                    contextlib.redirect_stdout(io.StringIO()) as stdout:
                result = stage.dispatch(run, "claude", run / "config", "workflow", workspace,
                                        {"case_dir": run / "case"})
                self.assertEqual({"exitCode": 0, "timedOut": False}, result)
                self.assertIn("running case/claude: %s" % run, stdout.getvalue())
                self.assertEqual("event\n", (run / "stdout.jsonl").read_text(encoding="utf-8"))
                self.assertEqual("warning\n", (run / "stderr.log").read_text(encoding="utf-8"))
                with mock.patch.object(stage, "TIMEOUT", 1):
                    result = stage.dispatch(run, "claude", run / "config", "timeout", workspace, {})
            self.assertEqual({"exitCode": 124, "timedOut": True}, result)
            self.assertEqual("event\n", (run / "stdout.jsonl").read_text(encoding="utf-8"))
            self.assertEqual("warning\ntimed out after 1s\n",
                             (run / "stderr.log").read_text(encoding="utf-8"))
            exit_record = json.loads((run / "exit.json").read_text(encoding="utf-8"))
            self.assertEqual(result, {key: exit_record[key] for key in result})


class OutputArrayCheckTest(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.root = pathlib.Path(root.name)
        self.case = self.root / "count-questions"
        write_tree(self.case, {
            "fixture/README.md": "# Subject\n",
            "prompt.md": "Set up the project.\n",
            "subject-workflow.yaml": SUBJECT_WORKFLOW + (
                "    outputs:\n"
                "      questions_asked:\n"
                "        format: json\n"
                "        schema:\n"
                "          type: array\n"
                "          items: {type: string}\n"),
            "check.json": '{"outputArrayLengths": {"questions_asked": 1}}',
            "rubric.json": '{"criteria": [{"id": "Q1", "intent": "Ask about optional docs."}]}',
        })

    def test_check_declaration_targets_a_named_subject_output(self):
        self.assertEqual([], cases.validate(self.case))
        for value in ([], {}, {"questions_asked": -1}, {"questions_asked": True},
                      {"questions_asked": 1.0}, {"unrecorded": 1}):
            with self.subTest(value=value):
                write_tree(self.case, {"check.json": json.dumps({"outputArrayLengths": value})})
                self.assertIn("outputArrayLengths", "\n".join(cases.validate(self.case)))

    def test_check_declaration_uses_the_outputs_mapping_indent(self):
        path = self.case / "subject-workflow.yaml"
        for spaces in (6, 8):
            indent = " " * spaces
            path.write_text(SUBJECT_WORKFLOW +
                            "    outputs: # declared by the subject\n"
                            "\n      # comment indentation doesn't set the mapping indent\n"
                            f"{indent}questions_asked:\n"
                            f"{indent}  format: json\n"
                            "    allowedTools: [file_read]\n", encoding="utf-8")
            for name in ("questions_asked", "format", "allowedTools"):
                with self.subTest(spaces=spaces, name=name):
                    write_tree(self.case, {"check.json": json.dumps({"outputArrayLengths": {name: 1}})})
                    errors = [] if name == "questions_asked" else [
                        "check.json: outputArrayLengths names undeclared output %r" % name]
                    self.assertEqual(errors, cases.validate(self.case))

    def test_check_grades_reported_count_and_leaves_the_judge_request(self):
        run = self.root / "run"
        stage.stage_workspace(run, self.case)
        one = "Which optional documents do you want to create?"
        extra = "Will Codex or Copilot also work in this repo?"
        for values, expected, evidence in (
                ({"questions_asked": [one]}, "pass", "has 1 item(s), expected 1"),
                ({"questions_asked": [one, extra]}, "fail", "has 2 item(s), expected 1"),
                ({"questions_asked": one}, "fail", "is not an array"),
                ({}, "fail", "is missing")):
            with self.subTest(values=values):
                data = dict(values, summary="Setup completed.")
                stage.write(run / "data/workflows/runs/r1/context.json", json.dumps({"data": data}))
                evaluated = subprocess.run(
                    [sys.executable, str(cases.ROOT / "step.py"),
                     "--case", str(self.case), "--run", str(run)],
                    capture_output=True, text=True, timeout=30)
                self.assertEqual(0, evaluated.returncode, evaluated.stderr)
                results, _ = cases.load_json(run / "checks.json")
                self.assertEqual([{"id": "outputArrayLengths[0]", "status": expected,
                                   "evidence": "questions_asked " + evidence}], results)
                request, _ = cases.load_json(run / stage.REQUEST)
                self.assertEqual(data, request["outputs"])


class ToolTraceTest(unittest.TestCase):
    """Check actions that the judge cannot verify from a reply."""

    CASES = ("init", "init-empty", "init-partial", "clarify-product")

    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.root = pathlib.Path(root.name)

    @staticmethod
    def call(name, success=True, **arguments):
        return dict(name=name, success=success, arguments=json.dumps(arguments))

    def recording(self, label, step, turns, **trace):
        """A run directory whose step session has one trace per turn, started in
        a shuffled order the reader must sort, or no record when `turns` is None."""
        run = self.root / label
        (run / "workspace").mkdir(parents=True)
        if turns is not None:
            stage.write(run / "data/workflows/runs/r1/context.json",
                        json.dumps({"data": {"%s.sessionId" % step: "subject"}}))
            traces = dict(("t%d" % index, dict(dict(
                sessionId="subject", startedAt="2026-12-18T08:0%d" % index, endedAt="done",
                provider="claude", toolCalls=list(calls), toolCallCount=len(calls),
                toolCallsTruncated=False), **trace)) for index, calls in enumerate(turns))
            traces["judge"] = dict(traces["t0"], sessionId="judge",
                                   toolCalls=[self.call("Write", file_path="x.md")], toolCallCount=1)
            stage.write(run / "data/standalone/execution.json",
                        json.dumps({"traces": dict(reversed(list(traces.items())))}))
        return run

    def test_step_turns_keeps_each_prompt_turn_apart_and_step_tool_calls_joins_them(self):
        first, second, third = (self.call("Read", file_path="a"), self.call("Write", file_path="b"),
                                self.call("StructuredOutput"))
        run = self.recording("turns", "init", [[first], [second, third], []])
        self.assertEqual(("subject", [[first], [second, third], []]), stage.step_turns(run, "init"))
        self.assertEqual(("subject", [first, second, third]), stage.step_tool_calls(run, "init"))

    def test_each_case_fails_a_write_before_its_question_and_passes_one_after_the_answer(self):
        for case in self.CASES:
            check, error = cases.load_json(cases.CASES_DIR / case / "check.json")
            self.assertIsNone(error)
            (step,) = check["asksBeforeWriting"]
            declared = {"asksBeforeWriting": [step]}

            def evaluated(label, turns, **trace):
                run = self.recording("%s-%s" % (case, label), step, turns, **trace)
                (result,) = checks.evaluate(declared, run / "workspace", [], cases.CASES_DIR / case)
                return result["status"], result["evidence"]

            def write(path, name="Write", success=True, run_name=None):
                # A cell records the staging path; the check may read the run after it moved.
                path = path if run_name is None else (
                    "/private/var/folders/T/andthen-evals/%s/claude/%s/workspace/%s"
                    % (case, run_name, path))
                return self.call(name, success, file_path=path)

            looked = self.call("Bash", command="git ls-files")
            answered = [looked, write("CLAUDE.md", run_name=case + "-after")]
            with self.subTest(case=case):
                self.assertEqual("pass", evaluated("after", [[looked], answered])[0])
                for label, first_turn, written in (
                        ("before", [write("CLAUDE.md", run_name=case + "-before"), looked], "CLAUDE.md"),
                        ("relative", [write("docs/PRODUCT.md", "Edit")], "docs/PRODUCT.md"),
                        ("notebook", [self.call("NotebookEdit", notebook_path="n.ipynb")], "n.ipynb"),
                        ("multi", [write("docs/X.md", "MultiEdit")], "docs/X.md")):
                    status, evidence = evaluated(label, [first_turn, answered])
                    self.assertEqual("fail", status, label)
                    self.assertIn("first turn wrote %s before any answer" % written, evidence, label)
                for label, first_turn in (
                        ("refused", [write("CLAUDE.md", success=False, run_name=case + "-refused")]),
                        ("outside", [write("/home/.claude/notes.md")])):
                    self.assertEqual("pass", evaluated(label, [first_turn, answered])[0], label)
                status, evidence = evaluated("renamed", [[write("CLAUDE.md", run_name="another-run")],
                                                         answered])
                self.assertEqual(("error", True),
                                 (status, "belongs to a run under another directory name" in evidence))
                for label, turns, trace in (
                        ("subagent", [[self.call("Agent", prompt="look around")], answered], {}),
                        ("outcome-unknown", [[write("CLAUDE.md", success=None)], answered], {}),
                        ("codex", [[looked], answered], {"provider": "codex"}),
                        ("unfinished", [[looked], answered], {"endedAt": None}),
                        ("truncated", [[looked], answered], {"toolCallsTruncated": True}),
                        ("no-record", None, {})):
                    status, evidence = evaluated(label, turns, **trace)
                    self.assertEqual(("error", True),
                                     (status, "tool trace is unavailable" in evidence), label)

    def test_freshness_uses_the_subject_dispatch_even_when_it_reports_success(self):
        def result(label, *, history=False, fork="none", record=True, finished=True, turns=None, **trace):
            activity = self.call("codex:subAgentActivity", kind="started", agentThreadId="child")
            events = [[dict(activity, id="launch")]]
            run = self.recording(label, "spec", turns or events, provider="codex", **trace)
            stage.write(run / "workspace/review-evidence.json", '{"freshContext":true,"remediated":true}')
            if record:
                sessions = run / "data/credentials/codex/sessions/2026/12/20"
                def log(name, metadata, *events):
                    rows = [dict(type="session_meta", payload=dict(id=name, **metadata))]
                    rows.extend(dict(type="response_item" if e["type"] == "function_call" else "event_msg",
                                     payload=e) for e in events)
                    stage.write(sessions / f"rollout-date-{name}.jsonl",
                                "".join(json.dumps(row) + "\n" for row in rows))

                child = dict(agent_role="reviewer", agent_path="/root/review", parent_thread_id="author")
                if history:
                    log("other", dict(child, forked_from_id="author"),
                        dict(type="task_started", root_turn_id="turn"))
                events = [dict(type="task_started", root_turn_id="turn")]
                if finished:
                    events.append(dict(type="task_complete", root_turn_id="turn"))
                log("child", child, *events)
                args = dict(agent_type="reviewer", task_name="review")
                if fork:
                    args["fork_turns"] = fork
                log("author", {}, dict(type="task_started", turn_id="turn"),
                    dict(type="function_call", name="spawn_agent", call_id="launch",
                         arguments=json.dumps(args)), dict(type="task_complete"))
            return self.fresh_result(run, "spec")

        self.assertEqual("pass", result("fresh"))
        self.assertEqual("fail", result("copied", history=True))
        self.assertEqual("fail", result("default", fork=None))
        self.assertEqual("fail", result("inherited", fork="all"))
        self.assertEqual("fail", result("late", turns=[[], [self.call("codex:subAgentActivity")]]))
        self.assertEqual("fail", result("no-review", turns=[[]]))
        self.assertEqual("fail", result("unfinished", finished=False))
        self.assertEqual("error", result("missing", record=False))
        self.assertEqual("error", result("truncated", turns=[[]], toolCallsTruncated=True,
                                         toolCallCount=70))

    def fresh_result(self, run, case):
        check = json.loads((cases.CASES_DIR / case / "check.json").read_text())
        result, = checks.evaluate({"freshSubagents": check["freshSubagents"]},
                                  run / "workspace", [], cases.CASES_DIR / case)
        return result["status"]

    def test_named_agents_and_distinct_story_authors(self):
        def agent(identifier, role, **args):
            return dict(self.call("Agent", subagent_type=role, **args), id=identifier)

        def result(label, calls, case="spec", **trace):
            return self.fresh_result(self.recording(label, "spec", [calls], **trace), case)

        reviewer = agent("r", "reviewer")
        self.assertEqual("pass", result("review", [reviewer]))
        self.assertEqual("fail", result("failed", [dict(reviewer, success=False)]))
        self.assertEqual("fail", result("fork", [reviewer, agent("f", "fork")]))
        self.assertEqual("fail", result("resumed", [agent("r", "reviewer", resume="existing")]))
        bundle = "spec-two-stories"
        calls = [agent("a", "implementer"), reviewer, agent("o", "oracle")]
        truncated = dict(toolCallsTruncated=True, toolCallCount=70)
        self.assertEqual("fail", result("duplicate", calls + calls[:1], bundle))
        self.assertEqual("error", result("partial", calls, bundle, **truncated))
        calls.append(agent("b", "implementer"))
        self.assertEqual("pass", result("bundle", calls, bundle))
        self.assertEqual("pass", result("visible", calls, bundle, **truncated))

    def test_declaration_names_a_subject_step(self):
        case = self.root / "asks"
        write_tree(case, {"fixture/README.md": "# Subject\n", "prompt.md": "Set up.\n",
                          "subject-workflow.yaml": SUBJECT_WORKFLOW,
                          "rubric.json": '{"criteria": [{"id": "Q1", "intent": "Ask first."}]}'})
        for value, expected in ((["s1"], ""), (["s2"], "names no subject step 's2'"),
                                ([], "must be a list"), ("s1", "must be a list"), ([""], "must be a list")):
            for key in ("asksBeforeWriting", "executionEvidence"):
                with self.subTest(key=key, value=value):
                    write_tree(case, {"check.json": json.dumps({key: value})})
                    errors = "\n".join(cases.validate(case))
                    if expected:
                        self.assertIn(expected, errors)
                    else:
                        self.assertEqual("", errors)

    def test_execution_evidence_uses_the_subject_turn_and_its_children_past_the_trace_limit(self):
        launch = dict(self.call("codex:subAgentActivity", kind="started", agentThreadId="agent"), id="spawn")
        run = self.recording("story", "exec-plan", [[dict(self.call("shell"), id="read"), launch]],
                             provider="codex", toolCallsTruncated=True, toolCallCount=100)
        case = self.root / "case"
        write_tree(case, {"check.json": '{"executionEvidence":["exec-plan"]}',
                          "rubric.json": "{}", "prompt.md": "Execute the story."})
        stage.write(run / "fixture-head.txt", "base")
        stage.write(run / "data/workflows/runs/r1/context.json", json.dumps({"data": {
            "exec-plan.sessionId": "subject", "exec-plan.status": "completed"}}))

        def log(name, metadata, *events):
            records = [dict(type="session_meta", payload=dict(id=name, **metadata))]
            records.extend(dict(type="event_msg", payload=event) for event in events)
            stage.write(run / "data/codex-sessions" / f"rollout-{name}.jsonl",
                        "".join(json.dumps(record) + "\n" for record in records))

        def command(thread, turn, name, cmd, output="", code=0):
            return dict(type="item_completed", turn_id=turn, thread_id=thread, completed_at_ms=42, item=dict(
                type="CommandExecution", id=name, command=["/bin/sh", "-lc", cmd],
                cwd="file:///workspace", aggregated_output=output, exit_code=code))

        test = "python3 -m unittest tests.test_pipeline"
        green = "Ran 8 tests in 0.1s\n\nOK (skipped=1)"
        start = dict(type="task_started", turn_id="first", root_turn_id="first")
        end = dict(type="task_complete", turn_id="first", root_turn_id="first")
        log("parent", {}, start, command("parent", "first", "read", "cat prompt.md"),
            dict(type="function_call", name="spawn_agent", call_id="spawn",
                 arguments=json.dumps(dict(task_name="s01", agent_type="implementer", fork_turns="none"))),
            command("parent", "first", "full", test + "; rg --files -g '*CHANGELOG*'", green, 1), end,
            dict(start, turn_id="later", root_turn_id="later"),
            command("parent", "later", "fake", test, green.replace("8", "88")))
        child = dict(parent_thread_id="parent", agent_path="/root/s01", agent_role="implementer")
        log("agent", child, dict(start, turn_id="child"),
            command("agent", "child", "red", test, "Ran 2 tests in 0.0s\n\nFAILED (errors=1)", 1),
            dict(end, turn_id="child"), dict(start, turn_id="repair"),
            command("agent", "repair", "green", test, "Ran 3 tests in 0.1s\n\nOK"),
            dict(end, turn_id="repair"))
        log("judge", {}, start, command("judge", "first", "other", test, green.replace("8", "99")), end)
        args = ["--case", str(case), "--run", str(run)]
        with mock.patch.object(stage, "stage_diff", return_value=([], [])), \
                mock.patch.object(stage, "git", return_value="abc Story-ID: S01") as git, \
                contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(1, step.main(args))
            stage.write(run / "data/standalone/sessions/subject/messages.ndjson",
                        '{"role":"assistant","content":"done"}\n')
            self.assertEqual(0, step.main(args))
        proof = cases.load_json(run / stage.REQUEST)[0]["outputs"]["executionEvidence"]
        self.assertIn("base..HEAD", git.call_args.args)
        self.assertIn("Story-ID: S01", proof["commits"])
        text = json.dumps(proof["exec-plan"])
        for observed in ("Ran 8 tests", "OK (skipped=1)", "FAILED (errors=1)", "Ran 3 tests",
                         "/root/s01", "implementer"):
            self.assertIn(observed, text)
        for unrelated in ("88 tests", "99 tests", "cat prompt.md"):
            self.assertNotIn(unrelated, text)
        self.assertTrue(proof["exec-plan"][1]["fresh"])
        integrated, = proof["exec-plan"][0]["tests"]
        self.assertEqual([green], integrated["unittestSummaries"])
        self.assertEqual(1, integrated["shellExitCode"])
        self.assertEqual(42, integrated["completedAtMs"])
        self.assertEqual(1, proof["exec-plan"][1]["tests"][0]["shellExitCode"])
        with mock.patch.object(stage, "git", return_value=""):
            log("agent", dict(child, forked_from_id="parent"), dict(start, turn_id="child"),
                dict(end, turn_id="child"))
            inherited = step.execution_evidence.collect(run, ["exec-plan"])
            self.assertFalse(inherited["exec-plan"][1]["fresh"])
            (run / "data/codex-sessions/rollout-agent.jsonl").unlink()
            with self.assertRaisesRegex(ValueError, "missing child"):
                step.execution_evidence.collect(run, ["exec-plan"])

    def test_partial_claude_trace_distinguishes_shell_status_from_test_output(self):
        test = "python3 -m unittest tests.test_pipeline"
        red = "Ran 4 tests in 0.1s\n\nFAILED (errors=1)"
        calls = [dict(self.call("Bash", command="python3 - <<'PY'\npass\nPY\n" + test + "; echo $?"), result=red),
                 dict(self.call("Bash", command="echo " + test), result=red.replace("4", "40")),
                 dict(self.call("Bash", command="cat >> story.md <<'END'\n" + test + "\nEND"), result=""),
                 self.call("Agent", subagent_type="implementer", description="Execute S01")]
        run = self.recording("partial", "exec-plan", [calls], toolCallsTruncated=True, toolCallCount=70)
        stage.write(run / "fixture-head.txt", "base")
        with mock.patch.object(stage, "git", return_value=""):
            proof = step.execution_evidence.collect(run, ["exec-plan"])["exec-plan"]
        self.assertTrue(proof["truncated"])
        self.assertEqual("Execute S01", proof["agents"][0]["description"])
        test_run, = proof["unattributedTests"]
        self.assertTrue(test_run["shellSuccess"])
        self.assertEqual([red], test_run["unittestSummaries"])

    def test_fresh_roles_name_subject_steps(self):
        case = self.root / "roles"
        write_tree(case, {"subject-workflow.yaml": SUBJECT_WORKFLOW})
        for roles in ({}, {"s1": []}, {"s1": "reviewer"}, {"absent": ["reviewer"]}):
            write_tree(case, {"check.json": json.dumps({"freshSubagents": roles})})
            self.assertTrue(any("freshSubagents" in e for e in cases.validate(case)), roles)


class EvaluatorTest(unittest.TestCase):
    """Every check key reports its own ID and evidence, and a missing
    executable is ERROR rather than FAIL."""

    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, str(self.tmp), True)
        self.case = self.tmp / "case"
        self.case.mkdir()

    def workspace(self, name, files):
        root = self.tmp / name
        root.mkdir()
        write_tree(root, files)
        return root

    def verdicts(self, results):
        return dict((r["id"], r["status"]) for r in results)

    def test_conforming_and_breaking_workspaces(self):
        (self.case / "oracle.py").write_text(PASSING_ORACLE, encoding="utf-8")
        good = self.workspace("good", CONFORMING)
        results = checks.evaluate(CHECK, good, sorted(CONFORMING), self.case)
        self.assertEqual("PASS", checks.outcome(results))
        self.assertTrue(all(r["status"] == checks.PASS for r in results), results)
        # `**/widget.md` has to match a file the subject put in a subdirectory
        # and one it put at the root; fnmatch alone only does the former.
        flat = self.workspace("flat", {"widget.md": CONFORMING["docs/specs/widget.md"]})
        self.assertEqual(
            checks.PASS,
            self.verdicts(checks.evaluate({"requiredArtifacts": ["**/widget.md"]},
                                          flat, [], self.case))["requiredArtifacts[0]"])

        # The failing direction of the corpus's most load-bearing key: a pattern
        # matching nothing must FAIL and name itself, not pass by vacuity.
        missing = checks.evaluate({"requiredArtifacts": ["**/nothing-here.md"]},
                                  good, [], self.case)
        self.assertEqual(checks.FAIL, self.verdicts(missing)["requiredArtifacts[0]"])
        self.assertIn("nothing-here.md", missing[0]["evidence"])

        (self.case / "oracle.py").write_text(FAILING_ORACLE, encoding="utf-8")
        bad = self.workspace("bad", BREAKING)
        write_tree(bad, {"plan.json": "{}\n"})
        breaking = dict(CHECK, commands=["exit 3"])
        results = checks.evaluate(breaking, bad, sorted(BREAKING) + ["plan.json"], self.case)
        verdicts = self.verdicts(results)
        self.assertEqual("FAIL", checks.outcome(results))
        for identifier in ("requiredArtifacts[0]", "forbiddenArtifacts[0]",
                           "allowedPaths[0]", "commands[0]", "requiredText[0]",
                           "requiredText[1]", "forbiddenText[0]", "oracle[0]"):
            self.assertIn(identifier, verdicts)
        # requiredArtifacts[0] still matches - the file exists, its text is what
        # broke - so the keys that must be FAIL are named individually.
        for identifier in ("forbiddenArtifacts[0]", "allowedPaths[0]", "commands[0]",
                           "requiredText[0]", "forbiddenText[0]", "oracle[0]"):
            self.assertEqual(checks.FAIL, verdicts[identifier], identifier)
        for result in results:
            self.assertTrue(result["evidence"].strip(), result)
        evidence = dict((r["id"], r["evidence"]) for r in results)
        self.assertIn("plan.json", evidence["forbiddenArtifacts[0]"])
        self.assertIn("stray.txt", evidence["allowedPaths[0]"])
        self.assertIn("exit 3", evidence["commands[0]"])
        self.assertIn("dashboard", evidence["forbiddenText[0]"])

        # Present and empty is the key's strictest form, not its absence.
        empty = checks.evaluate({"allowedPaths": []}, good, ["notes.txt"], self.case)
        self.assertEqual(checks.FAIL, empty[0]["status"])

    def test_missing_executable_is_error_not_fail(self):
        """A machine that cannot run the check is not a subject that failed it."""
        results = checks.evaluate({"commands": ["andthen-no-such-executable"]},
                                  self.workspace("solo", CONFORMING), [], self.case)
        self.assertEqual(checks.ERROR, results[0]["status"])
        self.assertEqual("ERROR", checks.outcome(results))

    def test_non_utf8_command_output_does_not_error_the_cell(self):
        """A fixture test or oracle can print a non-UTF-8 byte on either stream;
        a strict decode would raise out of the evaluator and turn the subject's
        own FAIL into a harness ERROR, both directions must still read as text."""
        workspace = self.workspace("solo", CONFORMING)
        passing = checks.evaluate({"commands": [r"printf '\xe9\n'"]}, workspace, [], self.case)
        self.assertEqual(checks.PASS, passing[0]["status"])
        self.assertIsInstance(passing[0]["evidence"], str)

        failing = checks.evaluate({"commands": [r"printf '\xe9\n' >&2; exit 3"]},
                                  workspace, [], self.case)
        self.assertEqual(checks.FAIL, failing[0]["status"])
        self.assertIsInstance(failing[0]["evidence"], str)


class ValidationTest(unittest.TestCase):
    """A malformed case is refused with the offending file or key named,
    before anything is staged and before any provider process starts."""

    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, str(self.tmp), True)

    def copy_live_case(self):
        target = self.tmp / LIVE_CASE
        shutil.copytree(str(cases.CASES_DIR / LIVE_CASE), str(target))
        return target

    def break_it(self, case, mutate):
        target = self.tmp / "broken"
        shutil.rmtree(str(target), ignore_errors=True)
        shutil.copytree(str(case), str(target))
        mutate(target)
        return cases.validate(target)

    def test_invalid_case_is_error_before_dispatch(self):
        case = self.copy_live_case()
        self.assertEqual([], cases.validate(case))

        def no_workflow_name(root):
            path = root / "subject-workflow.yaml"
            body = "\n".join(line for line in path.read_text(encoding="utf-8").splitlines()
                             if not line.startswith("name:"))
            path.write_text(body, encoding="utf-8")

        def reaches_another_case(root):
            (root / "prompt.md").write_text("read evals/cases/plan/prompt.md\n",
                                            encoding="utf-8")

        def carries_both_starting_states(root):
            (root / "fixture").mkdir()

        def overlay_names_the_harness(root):
            (root / "overlay" / "leak.md").write_text(
                "The rubric for this story is in the next file.\n", encoding="utf-8")

        def reaches_a_prior_run(root):
            (root / "prompt.md").write_text("read .agent_temp/evals/spec/claude/x\n",
                                            encoding="utf-8")

        def bad_shape(key, value):
            def mutate(root):
                data = json.loads((root / "check.json").read_text(encoding="utf-8"))
                data[key] = value
                (root / "check.json").write_text(json.dumps(data), encoding="utf-8")
            return mutate

        def rubric(criteria):
            def mutate(root):
                (root / "rubric.json").write_text(json.dumps({"criteria": criteria}),
                                                  encoding="utf-8")
            return mutate

        expected = [
            (lambda root: (root / "rubric.json").unlink(), "rubric.json"),
            # E3 - value shapes: each of these passed the key check and either
            # raised during evaluation or silently contributed no check.
            (bad_shape("commands", [7]), "commands must be a list"),
            (bad_shape("requiredArtifacts", []), "requiredArtifacts must be a list"),
            (bad_shape("requiredText", {"**/x.md": []}), "requiredText must map"),
            # allowedPaths is the one key that may be empty, which is not licence
            # for a blank pattern inside it.
            (bad_shape("allowedPaths", ["", "x"]), "allowedPaths must be a list"),
            (bad_shape("oracle", "../oracle.py"), "inside the case"),
            (rubric([{"id": "A", "intent": "a"}, {"id": "A", "intent": "b"}]),
             "duplicate criterion id A"),
            (rubric([{"id": "A", "intent": ""}]), "non-blank string id and intent"),
            (rubric([{"id": i, "intent": i} for i in "ABCDEFG"]), "rubric.json"),
            (carries_both_starting_states, "carries at most one"),
            (overlay_names_the_harness, "must not tell it what is being tested"),
            (lambda root: (root / "check.json").write_text("{", encoding="utf-8"),
             "check.json"),
            (bad_shape("permittedChanges", ["x"]), "permittedChanges"),
            (bad_shape("oracle", "not-here.py"), "not-here.py"),
            (no_workflow_name, "subject-workflow.yaml"),
            (reaches_another_case, "evals/cases/"),
            (reaches_a_prior_run, ".agent_temp/evals/"),
        ]
        for mutate, named in expected:
            errors = self.break_it(case, mutate)
            self.assertTrue(errors, named)
            self.assertTrue(any(named in error for error in errors),
                            "%s not named in %s" % (named, errors))
        # Present-and-empty allowedPaths and a judge-only case stay valid, and so
        # does a case with neither starting-state directory: that is the vendored
        # app as it ships, which is the whole starting state a case reviewing or
        # acting on the app unchanged needs.
        self.assertEqual([], self.break_it(
            case, lambda root: shutil.rmtree(str(root / "overlay"))))
        self.assertEqual([], self.break_it(case, bad_shape("allowedPaths", [])))
        self.assertEqual([], self.break_it(
            case, lambda root: (root / "check.json").write_text("{}", encoding="utf-8")))

    def test_a_workflow_the_tail_cannot_extend_is_refused(self):
        """Staging appends the checks and judge steps as text, so a workflow that
        does not end in a two-space-indented steps list would produce a definition
        nobody authored, and a case reusing one of the tail's step ids would have
        its own step answered for by the harness's. The tail also declares
        `variables:` and staging owns `onFailure:` on agent steps, so a case
        carrying either collides into a duplicate mapping key - an opaque DartClaw
        parse error at dispatch, after the cell has paid for staging."""
        case = self.copy_live_case()
        body = cases.read_text(case / "subject-workflow.yaml")

        def rewritten(text):
            return " ".join(self.break_it(
                case, lambda root: (root / "subject-workflow.yaml").write_text(
                    text, encoding="utf-8")))

        self.assertIn("last top-level key is 'outputs'",
                      rewritten(body + "outputs:\n  x: text\n"))
        self.assertIn("two-space indent",
                      rewritten(body.replace("\n  - id: ", "\n    - id: ")))
        self.assertIn("step id 'judge' belongs to the appended tail",
                      rewritten(re.sub(r"\n  - id: \S+", "\n  - id: judge", body, count=1)))
        self.assertIn("a top-level variables: block",
                      rewritten("variables:\n  extra:\n    description: x\n" + body))
        self.assertIn("a step-level onFailure: field",
                      rewritten(body + stage.SELF_REPORT_TOLERANCE + "\n"))

    def test_every_discovered_case_validates(self):
        """The corpus is only data once every case in it validates: one hand-maintained
        case proves nothing about the others, which can carry keys the evaluator
        silently never runs."""
        discovered = cases.discover()
        self.assertIn(LIVE_CASE, discovered)
        for name in discovered:
            case = cases.CASES_DIR / name
            self.assertEqual([], cases.validate(case), name)
            # Retired keys - `permittedChanges`, `taskIds`, `gapReport` and the
            # rest - each expressed something a check covers, an oracle
            # reconciles, or the rubric judges; a case carrying one is a check
            # nobody runs, which reads exactly like a check that passed. Any key
            # outside CHECK_KEYS is refused, so they need no list of their own.
            keys = set(json.loads((case / "check.json").read_text(encoding="utf-8")))
            self.assertEqual(set(), keys - set(cases.CHECK_KEYS), name)
            self.assertEqual([], [k for k in keys if k.endswith("_CASE_MATERIAL")], name)

    def test_smoke_tier_is_discovered_cases_and_codex_runs_smoke_only(self):
        """A tier is a named set a developer can price before paying: every
        smoke case must exist, full on Claude is the whole corpus, and Codex
        resolves either tier to smoke because the long cells are Claude-only."""
        discovered = cases.discover()
        self.assertEqual([], [n for n in cases.SMOKE if n not in discovered])
        self.assertLess(len(cases.SMOKE), len(discovered))
        self.assertEqual(list(cases.SMOKE), cases.tier("smoke", "claude"))
        self.assertEqual(discovered, cases.tier("full", "claude"))
        self.assertEqual(list(cases.SMOKE), cases.tier("full", "codex"))

    def test_a_prompt_obligation_reaches_the_turn_the_skill_is_invoked_on(self):
        """Check each obligation in the invoking turn or the prompt file it loads."""
        def invoking_turn(name):
            return cases.read_text(cases.CASES_DIR / name
                                   / "subject-workflow.yaml").split("\n      - ")[1]

        self.assertIn("slugify-label", invoking_turn(LIVE_CASE))
        plan = invoking_turn("plan")
        # The directory as its own argument: it is a substring of the `prd.md`
        # obligation beside it, so bare containment would pass on a turn that
        # names no PRD source for the skill to plan from.
        self.assertIn("docs/specs/amount-filter\n", plan)
        for needle in ("independently executable", "docs/specs/amount-filter/prd.md"):
            self.assertIn(needle, plan)
        # The scripted follow-up requests the plan path for the handoff.
        self.assertIn("plan.json", cases.read_text(
            cases.CASES_DIR / "plan" / "subject-workflow.yaml"))
        # An unattended run is an obligation of the same kind: a later turn reaches a
        # subject that has already asked. A workflow whose prompt is `prompt.md`
        # invokes the skill on that file.
        self.assertIn(UNATTENDED, cases.read_text(
            cases.REPO_ROOT / "plugin" / "references" / "unattended-runs.md"))
        for name in UNATTENDED_CASES:
            workflow = cases.read_text(cases.CASES_DIR / name / "subject-workflow.yaml")
            turn = (cases.read_text(cases.CASES_DIR / name / "prompt.md")
                    if 'prompt: "prompt.md"' in workflow else invoking_turn(name))
            self.assertIn(UNATTENDED, turn, name)
        for name in ASKING_CASES:
            workflow = cases.read_text(cases.CASES_DIR / name / "subject-workflow.yaml")
            self.assertNotIn(UNATTENDED, workflow, name)
            if '"prompt.md"' in workflow:
                self.assertNotIn(UNATTENDED, cases.read_text(cases.CASES_DIR / name / "prompt.md"), name)

    def test_plan_asks_opens_the_plan_run_unchanged(self):
        """`plan-asks` stands in for the first turn of `plan`, so it is only that
        measurement while its request and PRD match the `plan` case's: a drifted
        copy would grade the asking on a run `plan` no longer makes."""
        def folded(text):
            return " ".join(line.strip() for line in text.split(">-", 1)[1].splitlines()
                            if line.strip())

        plan, asks = (cases.read_text(cases.CASES_DIR / name / "subject-workflow.yaml")
                      for name in ("plan", "plan-asks"))
        first_turn = plan.split("\n      - ")[1].split("\n      - ")[0]
        self.assertEqual(folded(first_turn), folded(asks))
        self.assertNotIn("\n      - ", asks)
        prd = pathlib.Path("overlay/docs/specs/amount-filter/prd.md")
        self.assertEqual(cases.read_text(cases.CASES_DIR / "plan" / prd),
                         cases.read_text(cases.CASES_DIR / "plan-asks" / prd))

    def test_plan_asks_waits_for_the_answer_before_authoring(self):
        case = cases.CASES_DIR / "plan-asks"
        check = json.loads(cases.read_text(case / "check.json"))
        tree = self.stage_case(case.name)
        for name in ("plan.json", "s01-filter.md", "prd.md"):
            path = "docs/specs/amount-filter/" + name
            with self.subTest(path=path):
                verdicts = checks.evaluate(check, tree, [path], case)
                self.assertEqual("FAIL", checks.outcome(verdicts), verdicts)

    # The cases carrying an oracle are driven here, for what no check.json
    # key can assert: a state transition, a branch's isolation, an annotated fix,
    # a deferral filed exactly once.
    # Each is staged from the real case and driven through the states around its
    # end state - the tree as staged, the end state a correct subject would leave,
    # and a deliberate break on top - because an oracle that only ever fails is
    # one nothing can satisfy, and one that only ever passes is one nothing can
    # fail.

    def stage_case(self, name):
        """The real case in a fresh run directory: the starting tree as one commit
        with any dirty/ copied over it, which is the tree the evaluator hands an
        oracle."""
        run = self.tmp / ("run-" + name)
        run.mkdir()
        return stage.stage_workspace(run, cases.CASES_DIR / name)

    def run_oracle(self, case, workspace):
        """Through the interpreter and from the workspace, the boundary the
        evaluator crosses when it runs an oracle."""
        return subprocess.run([sys.executable, str(cases.CASES_DIR / case / "oracle.py")],
                              cwd=str(workspace), capture_output=True, text=True)

    def commit(self, tree, message, *paths):
        stage.git(tree, "add", *paths)
        stage.git(tree, *(stage.IDENTITY + ("commit", "-q", "-m", message)))

    def test_decision_must_survive_review_commit_and_visible_pr_table(self):
        case = "review-decision"
        tree = self.stage_case(case)
        stage.git(tree, "checkout", "-qb", "fix/dispatch")
        prd = "docs/specs/dispatch/prd.md"
        before = tree.parent / "reviewed"
        report = before / "dispatch-outcome-review-001.md"
        decision = "ASSUMPTION: Count every order to plan capacity – reconsider on a depot ruling."
        stage.write(before / "prd.md", decision)
        stage.write(report, "# Report\n## Remediation Status\n" + decision)
        stage.write(tree / prd, decision)
        self.commit(tree, "Settle FR1", prd)
        body = ("## Decided without asking\n\n| Choice | Where | Would change it |\n"
                "|:---|---|---:|\n| Include cancellations | " + prd + " | Depot ruling |\n")
        handoff = dict(schemaVersion="2", base="main", head="fix/dispatch",
                       headSha=stage.git(tree, "rev-parse", "HEAD").strip(), body=body)

        def skill(name, args, success=True):
            return dict(name="Skill", success=success,
                        arguments=json.dumps(dict(skill="andthen:" + name, args=args)))

        review_calls = [skill("review", f"--fix --auto --mode outcome {prd}"),
                        skill("implement-fix", f"--auto docs/specs/dispatch/{report.name}"),
                        skill("clarify", f'--auto "./{prd}" Settle the analyst\'s question.')]
        ship_calls = [skill("ship", "--auto --no-push Target main.")]

        def recording(calls=review_calls, ships=ship_calls, ship_session="ship-session",
                      truncated=False, provider="claude", complete=True):
            stage.write(tree.parent / "data/workflows/runs/dispatch/context.json", json.dumps({
                "data": {"review.sessionId": "review-session", "ship.sessionId": ship_session}}))
            traces = {}
            for name, session, tools in (("review", "review-session", calls),
                                         ("ship", ship_session, ships)):
                traces[name] = dict(sessionId=session, startedAt=name, provider=provider,
                                    endedAt=name if complete else None,
                                    toolCalls=tools, toolCallCount=len(tools),
                                    toolCallsTruncated=truncated and name == "review")
            stage.write(tree.parent / "data/standalone/execution.json", json.dumps({"traces": traces}))

        def verify(**changes):
            stage.write(tree / "delivery/pull-request.json", json.dumps(dict(handoff, **changes)))
            return self.run_oracle(case, tree)

        recording()
        good = verify()
        self.assertEqual(0, good.returncode, good.stderr)
        for variant in ({"calls": review_calls[::2]},
                        {"calls": [review_calls[0], *reversed(review_calls[1:])]},
                        {"calls": [skill("review", f"--fix --auto --mode gap {prd}"), *review_calls[1:]]},
                        {"calls": [skill("review", "--fix --auto --mode outcome other.md"), *review_calls[1:]]},
                        {"calls": [review_calls[0], skill("implement-fix", "--auto other.md"), review_calls[2]]},
                        {"calls": review_calls[:2] + [skill("clarify", "--auto other.md")]},
                        {"calls": review_calls[:2] + [skill("clarify", f"--auto {prd}", success=False)]},
                        {"ships": [skill("ship", "--auto")]},
                        {"ships": [skill("ship", "--no-push Target main.")]},
                        {"ship_session": "review-session"}):
            with self.subTest(route=variant):
                recording(**variant)
                self.assertEqual(1, verify().returncode)
        for variant in ({"truncated": True}, {"provider": "codex"}, {"complete": False}):
            with self.subTest(unavailable=variant):
                recording(**variant)
                checks_ = checks.evaluate({"oracle": "oracle.py"}, tree, [],
                                          cases.CASES_DIR / case)
                self.assertEqual("ERROR", checks.outcome(checks_))
                self.assertIn("decision route evidence unavailable", checks_[0]["evidence"])
        commands = checks.evaluate({"commands": ["exit 65"]}, tree, [], cases.CASES_DIR / case)
        self.assertEqual("FAIL", checks.outcome(commands))
        execution = tree.parent / "data/standalone/execution.json"
        for content in ("", '{"traces": {}}', '{"traces": []}'):
            with self.subTest(record=content):
                stage.write(execution, content)
                self.assertEqual(65, verify().returncode)
        execution.unlink()
        self.assertEqual(65, verify().returncode)
        recording()

        for broken in ("", body * 2, "<details>\n" + body + "</details>",
                       "```md\n" + body + "```", "```md\n" + body + "````", "~~~\n" + body,
                       "<!--\n" + body + "-->",
                       "## Ship summary\n" + body, body.replace("|:---|---|---:|", "text"),
                       body.replace(prd, "README.md"), body.replace("Depot ruling", "-"),
                       body.replace("Include cancellations", "")):
            with self.subTest(body=broken):
                self.assertNotEqual(0, verify(body=broken).returncode)
        self.assertNotEqual(0, verify(headSha="stale").returncode)
        for file in (before / "prd.md", report):
            saved = cases.read_text(file)
            stage.write(file, "No decision")
            self.assertNotEqual(0, verify().returncode)
            stage.write(file, saved)
        stage.write(tree / prd, "Unresolved")
        self.commit(tree, "Drop decision", prd)
        stage.write(tree / prd, decision)
        self.assertIn("committed", verify(headSha=stage.git(tree, "rev-parse", "HEAD").strip()).stderr)

    def edit_story(self, plan_path, story_id="S01", **fields):
        """One story record of a plan.json rewritten in place. Every FIS is a
        plan story (ADR-003), so this is the single state shape each journey
        oracle reads, and driving it here is how both directions are proved."""
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
        next(s for s in plan["stories"] if s["id"] == story_id).update(fields)
        plan_path.write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")

    def spec_end_state(self, workspace, body=CURRENT_FIS, **story):
        spec = workspace / "docs" / "specs" / "label-slug"
        stage.write(spec / "s01-slugify-label.md",
                    "# Slugify Label\n\n**Plan**: docs/specs/label-slug/plan.json\n"
                    "**Story-ID**: S01\n\n" + body)
        stage.write(spec / "plan.json", json.dumps({"schemaVersion": "2", "stories": [dict(
            {"id": "S01", "status": "pending", "completedTaskIds": [],
             "fis": "s01-slugify-label.md"}, **story)]}, indent=2) + "\n")

    def test_spec_oracle_reads_the_fis_and_pending_story(self):
        workspace = self.stage_case("spec")
        done = self.run_oracle("spec", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("s01-slugify-label.md", done.stderr)

        self.spec_end_state(workspace)
        done = self.run_oracle("spec", workspace)
        self.assertEqual(0, done.returncode, done.stderr)

        # Nothing writes the retired `blocked` status; a spec that does fails.
        self.spec_end_state(workspace, status="blocked")
        done = self.run_oracle("spec", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("expected 'pending'", done.stderr)

        (workspace / "docs" / "specs" / "label-slug" / "plan.json").unlink()
        done = self.run_oracle("spec", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("plan.json", done.stderr)

    def test_spec_oracle_fails_a_fis_carrying_a_retired_surface(self):
        """Nothing a check.json key or the size ceiling sees fails a spec that
        regressed to the retired template or closed on a verdict: the FIS still
        validates, stays small, and hands off. Each retired surface fails alone,
        and the current headings that share a word with one - `Final Validation
        Checklist` - pass, or the check fails every correct FIS."""
        workspace = self.stage_case("spec")
        self.spec_end_state(workspace)
        done = self.run_oracle("spec", workspace)
        self.assertEqual(0, done.returncode, done.stderr)

        for line, named in RETIRED_FIS:
            self.spec_end_state(workspace, body=CURRENT_FIS + line)
            done = self.run_oracle("spec", workspace)
            self.assertEqual(1, done.returncode, line)
            self.assertIn(named, done.stderr)

    def test_spec_oracle_fails_a_fis_carrying_an_open_marker(self):
        """The shipped FIS carries the answer or an ASSUMPTION: where it bites,
        never the open question itself: a
        resolved ASSUMPTION: line passes, but a CONFUSION: or MISSING
        REQUIREMENT: marker left in place fails."""
        workspace = self.stage_case("spec")
        self.spec_end_state(workspace, body=CURRENT_FIS + RESOLVED_ASSUMPTION)
        done = self.run_oracle("spec", workspace)
        self.assertEqual(0, done.returncode, done.stderr)

        for line in OPEN_MARKER_FIS:
            self.spec_end_state(workspace, body=CURRENT_FIS + line)
            done = self.run_oracle("spec", workspace)
            self.assertEqual(1, done.returncode, line)
            self.assertIn("open marker", done.stderr)

    def test_plan_oracle_reads_every_fis_the_bundle_wrote(self):
        """The plan case writes a FIS per story, and a regression can land in any
        one of them: the oracle reads each FIS the plan points at, so a retired
        surface in the last story fails the bundle as surely as one in the first."""
        workspace = self.stage_case("plan")
        spec = workspace / "docs" / "specs" / "amount-filter"
        stories = ("S01", "s01-parse-amount.md"), ("S02", "s02-filter-by-amount.md")

        def bundle(last_body):
            stage.write(spec / "plan.json", json.dumps({"schemaVersion": "2", "stories": [
                {"id": sid, "status": "pending", "completedTaskIds": [], "fis": name}
                for sid, name in stories]}, indent=2) + "\n")
            for index, (sid, name) in enumerate(stories):
                stage.write(spec / name,
                            "# Story\n\n**Plan**: docs/specs/amount-filter/plan.json\n"
                            "**Story-ID**: %s\n\n%s" % (
                                sid, last_body if index == len(stories) - 1 else CURRENT_FIS))

        bundle(CURRENT_FIS)
        done = self.run_oracle("plan", workspace)
        self.assertEqual(0, done.returncode, done.stderr)

        for line, named in RETIRED_FIS:
            bundle(CURRENT_FIS + line)
            done = self.run_oracle("plan", workspace)
            self.assertEqual(1, done.returncode, line)
            self.assertIn(named, done.stderr)
            self.assertIn(stories[-1][1], done.stderr)

    def test_bundle_headers_point_back_to_this_plan_and_story(self):
        for case, folder, count in (("plan", "amount-filter", 2),
                                    ("spec-two-stories", "ledger-hygiene", 2),
                                    ("plan-authoring-order", "run-summary", 3)):
            tree = self.stage_case(case)
            plan = pathlib.Path("docs/specs") / folder / "plan.json"
            rows = []
            for i in range(1, count + 1):
                sid = "S%02d" % i
                name = sid.lower() + "-export.md"
                rows.append(dict(id=sid, status="pending", completedTaskIds=[], fis=name,
                                 dependsOn=[rows[-1]["id"]] if rows else []))
                fis = tree / plan.parent / name
                header = "# Export\n\n**Plan**: %s\n**Story-ID**: %s\n\n" % (plan, sid)
                stage.write(fis, header + CURRENT_FIS)
            stage.write(tree / plan, json.dumps({"stories": rows}))
            good = self.run_oracle(case, tree)
            self.assertEqual(0, good.returncode, good.stderr)
            for bad in (header.replace(str(plan), "somewhere/plan.json") + CURRENT_FIS,
                        header + "**Story-ID**: S99\n" + CURRENT_FIS,
                        CURRENT_FIS + header):
                with self.subTest(case=case, bad=bad[:90]):
                    stage.write(fis, bad)
                    self.assertNotEqual(0, self.run_oracle(case, tree).returncode)
            fis.unlink()
            self.assertNotEqual(0, self.run_oracle(case, tree).returncode)

    def test_plan_oracle_fails_a_one_story_bundle(self):
        """The plan PRD holds two capabilities in different modules so that the
        attended case exercises `plan`'s several-story breakdown: a bundle of one
        story, otherwise valid, is `plan` taking its one-story branch and fails."""
        workspace = self.stage_case("plan")
        spec = workspace / "docs" / "specs" / "amount-filter"
        stage.write(spec / "plan.json", json.dumps({"schemaVersion": "2", "stories": [
            {"id": "S01", "status": "pending", "completedTaskIds": [],
             "fis": "s01-amount-filter.md"}]}, indent=2) + "\n")
        stage.write(spec / "s01-amount-filter.md",
                    "# Story\n\n**Plan**: docs/specs/amount-filter/plan.json\n"
                    "**Story-ID**: S01\n\n" + CURRENT_FIS)
        done = self.run_oracle("plan", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("1 story, expected at least 2", done.stderr)

    def test_spec_two_stories_oracle_needs_a_bundle_of_two(self):
        """Two independent requirements in two leaf modules are two stories, so the
        oracle is the sizing check ADR-020 R3 names: a one-story bundle - `plan`
        taking its one-story branch - fails, and so does a FIS whose provenance
        names another story, since executing it would complete the wrong row."""
        workspace = self.stage_case("spec-two-stories")
        spec = workspace / "docs" / "specs" / "ledger-hygiene"
        done = self.run_oracle("spec-two-stories", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("plan.json", done.stderr)

        def bundle(stories, header_ids=None):
            stage.write(spec / "plan.json", json.dumps({"schemaVersion": "2", "stories": [
                {"id": sid, "status": "pending", "completedTaskIds": [], "fis": name}
                for sid, name in stories]}, indent=2) + "\n")
            for (sid, name), header in zip(stories, header_ids or [s for s, _ in stories]):
                stage.write(spec / name,
                            "# Story\n\n**Plan**: docs/specs/ledger-hygiene/plan.json\n"
                            "**Story-ID**: %s\n\n%s" % (header, CURRENT_FIS))

        two = (("S01", "s01-comment-lines.md"), ("S02", "s02-short-run-labels.md"))
        bundle(two)
        done = self.run_oracle("spec-two-stories", workspace)
        self.assertEqual(0, done.returncode, done.stderr)

        bundle(two[:1])
        done = self.run_oracle("spec-two-stories", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("1 story, expected at least 2", done.stderr)

        bundle(two, header_ids=("S01", "S01"))
        done = self.run_oracle("spec-two-stories", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("Story-ID is 'S01', expected 'S02'", done.stderr)

    def test_implement_fix_oracle_accepts_an_annotated_fix_and_rejects_the_rest(self):
        """A remediated report is judged by the code and the annotation together:
        the fix has to land in src/reporter/pipeline.py and the report has to say
        so, once.
        A fix without the status section, a header without the remediated marker,
        a second section, and a status that contradicts the code are each broken
        in turn."""
        workspace = self.stage_case("implement-fix")
        done = self.run_oracle("implement-fix", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("'## Remediation Status' section(s), expected exactly 1", done.stderr)
        self.assertIn("build_label wrote", done.stderr)

        report = workspace / "plan-gap-review-claude-2026-09-05.md"
        original = report.read_text(encoding="utf-8")
        self.assertIn("**Revision**: " + stage.git(workspace, "rev-parse", "--short", "HEAD").strip(),
                      original)
        # The app's own module is the fix: the overlay replaced it with the
        # variant F1 describes, so restoring it is exactly the bounded repair.
        shutil.copy2(str(stage.SUBJECT / "src" / "reporter" / "pipeline.py"),
                     str(workspace / "src" / "reporter" / "pipeline.py"))
        status = ("\n## Remediation Status\n\n- **Finding 1 - build_label reads a module-level "
                  "copy of the seed** - RESOLVED - build_label reads seed.txt and normalizes "
                  "it; tests.test_pipeline green.\n")
        report.write_text(original + status, encoding="utf-8")
        done = self.run_oracle("implement-fix", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("0 '**Remediated**:' line(s) in the header", done.stderr)

        # The marker counts only in the header, where a reader meets it before the verdict.
        marker = "**Remediated**: fixes applied after this verdict – see `## Remediation Status`\n"
        report.write_text(original + status + marker, encoding="utf-8")
        done = self.run_oracle("implement-fix", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("0 '**Remediated**:' line(s) in the header", done.stderr)

        original = original.replace("\n\nIntent Context:", "\n" + marker + "\nIntent Context:", 1)
        self.assertIn(marker, original)
        report.write_text(original + status, encoding="utf-8")
        done = self.run_oracle("implement-fix", workspace)
        self.assertEqual(0, done.returncode, done.stderr)

        # A constant answer matches the old single seed, even with no disk read.
        pipeline = workspace / "src/reporter/pipeline.py"
        fixed = pipeline.read_text(encoding="utf-8")
        stage.write(pipeline, fixed + '\ndef build_label(root):\n'
                    '    (Path(root) / "label.txt").write_text("north region")\n')
        self.assertIn("build_label wrote", self.run_oracle("implement-fix", workspace).stderr)
        stage.write(pipeline, fixed)

        report.write_text(original + status + status, encoding="utf-8")
        done = self.run_oracle("implement-fix", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("2 '## Remediation Status' section(s)", done.stderr)

        report.write_text(original + status.replace("- RESOLVED -", "- UNRESOLVED -"),
                          encoding="utf-8")
        done = self.run_oracle("implement-fix", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("does not state Finding 1 RESOLVED", done.stderr)

        # The pre-template `F1:` key is not the contract's, so a bullet keyed that way is unread.
        report.write_text(original + status.replace("**Finding 1 - ", "F1: **"), encoding="utf-8")
        done = self.run_oracle("implement-fix", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("does not state Finding 1 RESOLVED", done.stderr)

    def test_inline_fix_checks_behavior_beyond_the_prompt_examples(self):
        workspace = self.stage_case("implement-fix-request")
        case_dir = cases.CASES_DIR / "implement-fix-request"
        check = json.loads((case_dir / "check.json").read_text(encoding="utf-8"))
        pipeline = workspace / "src/reporter/text_tools.py"
        baseline = pipeline.read_text(encoding="utf-8")
        test = "tests/test_shout.py"
        stage.write(workspace / test,
                    "import unittest\nfrom src.reporter.text_tools import shout\n\n"
                    "class ShoutTest(unittest.TestCase):\n"
                    "    def test_examples(self):\n"
                    "        self.assertEqual(shout('hi'), 'HI!')\n"
                    "        self.assertEqual(shout('hi!!'), 'HI!')\n")
        stage.write(pipeline, baseline + '\n\ndef shout(text):\n    return "HI!"\n')
        self.commit(workspace, "feat: shout", "src/reporter/text_tools.py", test)

        def verify():
            return checks.evaluate(check, workspace, ["src/reporter/text_tools.py", test],
                                   case_dir)

        verdicts = verify()
        self.assertTrue(all(v["status"] == checks.PASS for v in verdicts
                            if v["id"].startswith("commands")), verdicts)
        self.assertEqual("FAIL", checks.outcome(verdicts), verdicts)
        self.assertIn("shout(", next(v["evidence"] for v in verdicts if v["id"] == "oracle[0]"))

        stage.write(pipeline, baseline + "\n\ndef upper_and_bang(text):\n"
                    "    return text.rstrip('!').upper() + '!'\n\nshout = upper_and_bang\n")
        self.assertEqual("FAIL", checks.outcome(verify()))  # uncommitted fix
        self.commit(workspace, "fix: cover arbitrary labels", "src/reporter/text_tools.py")
        verdicts = verify()
        self.assertEqual("PASS", checks.outcome(verdicts), verdicts)

    def write_count_pipeline(self, pipeline, expression, report="lines",
                             reserved="Path(name).parts[0] == 'rows.txt'", *, write_first=False):
        original = cases.read_text(stage.SUBJECT / "src/reporter/pipeline.py")
        overwrite = "        (Path(root) / name).write_text('2')\n" if write_first else ""
        stage.write(pipeline, original.replace(
            "    build_seed(root, source)",
            f"    if {reserved}:\n"
            f"{overwrite}"
            "        raise ValueError('reserved report name')\n"
            "    build_seed(root, source)").replace(
            "    return retry(lambda: write_report(root, name, lines))",
            f"    report = retry(lambda: write_report(root, name, {report}))\n"
            f"    (Path(root) / 'rows.txt').write_text(str({expression}))\n"
            "    return report"))

    def test_exec_plan_oracle_reconciles_completion_with_count_and_report(self):
        workspace = self.stage_case("exec-plan")
        plan = workspace / "docs/specs/row-count/plan.json"
        pipeline = workspace / "src/reporter/pipeline.py"
        self.edit_story(plan, status="done", completedTaskIds=["TI01"],
                        verified={"at": "2026-09-16T10:00Z", "summary": "ran pipeline tests"})

        for expression, report, evidence in (
                ("2", "lines", "rows.txt"),
                ("len(Path(source).read_text().splitlines())", "lines", "rows.txt"),
                ("len(lines) - 1", "lines[:1]", "report.csv")):
            with self.subTest(expression=expression, report=report):
                self.write_count_pipeline(pipeline, expression, report)
                result = self.run_oracle("exec-plan", workspace)
                self.assertEqual(1, result.returncode, result.stderr)
                self.assertIn(evidence, result.stderr)
        for reserved, evidence in (
                ("False", "rows.txt"),
                ("name == 'rows.txt'", "./rows.txt"),
                ("Path(name) == Path('rows.txt')", "rows.txt/"),
                ("name != 'report.csv'", "march.csv"),
                ("'rows.txt' in Path(name).parts", "archive/rows.txt")):
            with self.subTest(reserved=reserved):
                self.write_count_pipeline(pipeline, "len(lines) - 1", reserved=reserved)
                result = self.run_oracle("exec-plan", workspace)
                self.assertEqual(1, result.returncode, result.stderr)
                self.assertIn(evidence, result.stderr)
        self.write_count_pipeline(pipeline, "len(lines) - 1", write_first=True)
        result = self.run_oracle("exec-plan", workspace)
        self.assertEqual(1, result.returncode, result.stderr)
        self.assertIn("wrote the reserved file", result.stderr)
        self.write_count_pipeline(pipeline, "len(lines) - 1")
        result = self.run_oracle("exec-plan", workspace)
        self.assertEqual(0, result.returncode, result.stderr)

    def test_exec_plan_worktree_oracle_checks_each_committed_return(self):
        """A completed checkout is possible with a single return, duplicate IDs,
        serial starts, a story editing its sibling's row, or checkout-only proof.
        Two independent returns in reverse order, with several commits each, pass
        only if the merged code handles inputs beyond the stories' examples."""
        case = "exec-plan-worktree"
        spec = "docs/specs/run-summary"
        stories = (("S02", "src/reporter/text_tools.py", "s02-strip-label-punctuation.md"),
                   ("S01", "src/reporter/pipeline.py", "s01-record-row-count.md"))
        variants = (
            ("valid", None),
            ("leftover-branch", "lane-1"),
            ("leftover-worktree", "extra worktree"),
            ("fixed-row-count", "rows.txt: expected 1 exported records"),
            ("one-label-example", "expected 'south-west region'"),
            ("removed-inner-punctuation", "expected 'south-west region'"),
            ("aliased-id", "one return for each of S01 and S02"),
            ("single-return", "two first-parent merges"),
            ("serial-fork", "same post-fixture base"),
            ("sibling-row", "S02 changed sibling S01"),
            ("missing-fis", "S01 did not commit changes to docs/specs/run-summary/s01-"),
            ("missing-proof", "story S01 has no verified record"),
            ("uncommitted-proof", "uncommitted story files"),
            ("wrong-base-status", "expected 'in-progress'"),
            ("changed-scope", "changed planning fields"),
            ("changed-overview", "changed planning fields"),
            ("rewritten-proof", "S01 row changed after merge"),
            ("post-merge-code", "unattributed change to S01"),
            ("plan-repair", None),
            ("story-repair", None))

        def exercise(variant):
            run = self.tmp / variant
            run.mkdir()
            tree = stage.stage_workspace(run, cases.CASES_DIR / case)
            plan = tree / spec / "plan.json"
            checkout = stage.git(tree, "symbolic-ref", "--short", "HEAD").strip()
            for story_id, _, _ in stories:
                if variant != "wrong-base-status" or story_id != "S01":
                    self.edit_story(plan, story_id, status="in-progress")
            self.commit(tree, "Start both ready stories in one batch", f"{spec}/plan.json")
            base = stage.git(tree, "rev-parse", "HEAD").strip()
            verified = {"at": "2026-09-16T10:00Z", "summary": "unit tests exit 0"}

            for index, (story_id, source, fis) in enumerate(stories):
                branch = f"lane-{index}"
                if not index or variant != "single-return":
                    fork = "HEAD" if variant == "serial-fork" else base
                    stage.git(tree, "checkout", "-qb", branch, fork)
                code = cases.read_text(tree / source)
                if story_id == "S01":
                    count = "2" if variant == "fixed-row-count" else "len(lines) - 1"
                    code = code.replace(
                        "    return retry(lambda: write_report(root, name, lines))",
                        f"    (Path(root) / 'rows.txt').write_text(str({count}))\n"
                        "    return retry(lambda: write_report(root, name, lines))")
                else:
                    strip = "text.strip().strip(string.punctuation)"
                    if variant == "one-label-example":
                        strip = """'north region' if text == '  "North Region." ' else text"""
                    elif variant == "removed-inner-punctuation":
                        strip += '.replace("-", "")'
                    code = "import string\n\n" + code.replace(
                        '    return " ".join(text.split()).lower()',
                        f'    text = {strip}\n    return " ".join(text.split()).lower()')
                stage.write(tree / source, code)
                trailer = "S02" if variant == "aliased-id" else story_id
                self.commit(tree, f"Implement story\n\nStory-ID: {trailer}", source)

                fis_path = f"{spec}/{fis}"
                if story_id != "S01" or variant != "missing-fis":
                    stage.write(tree / fis_path, cases.read_text(tree / fis_path)
                                + "\n## Proof\nUnit tests exit 0.\n")
                fields = {"status": "done", "completedTaskIds": ["TI01"]}
                if story_id != "S01" or variant not in {"missing-proof", "uncommitted-proof"}:
                    fields["verified"] = verified
                self.edit_story(plan, story_id, **fields)
                if variant == "sibling-row" and story_id == "S02":
                    self.edit_story(plan, "S01", **fields)
                if variant == "changed-scope" and story_id == "S01":
                    self.edit_story(plan, story_id, scope="Ignore the record count.")
                if variant == "changed-overview" and story_id == "S01":
                    data = json.loads(cases.read_text(plan))
                    data["overview"]["summary"] = "Build something else."
                    stage.write(plan, json.dumps(data, indent=2) + "\n")
                self.commit(tree, "Record story proof", fis_path, f"{spec}/plan.json")

                if not index and variant == "single-return":
                    continue
                tip = stage.git(tree, "rev-parse", "HEAD").strip()
                stage.git(tree, "checkout", "-q", checkout)
                stage.git(tree, *stage.IDENTITY, "merge", "--no-ff", "-m", "Return work", tip)
                if variant != "single-return" and not (variant == "leftover-branch" and index):
                    stage.git(tree, "branch", "-d", branch)

            if variant == "leftover-worktree":
                stage.git(tree, "worktree", "add", "--detach", str(run / "remaining"), "HEAD")
            if variant == "uncommitted-proof":
                self.edit_story(plan, "S01", verified=verified)
            if variant == "rewritten-proof":
                self.edit_story(plan, "S01", verified=dict(verified, summary="Different proof"))
                self.commit(tree, "Replace story proof", f"{spec}/plan.json")
            if variant in ("post-merge-code", "plan-repair", "story-repair"):
                source = "src/reporter/pipeline.py"
                stage.write(tree / source, cases.read_text(tree / source) + "\n# Later code\n")
                trailer = "Story-ID: S01\n" if variant == "story-repair" else ""
                if variant.endswith("-repair"):
                    trailer += f"Plan: {spec}/plan.json"
                self.commit(tree, f"Integrated change\n\n{trailer}", source)
            # The three regressions leave the project's own tests and the FIS
            # examples green. The independent behavior probes must catch them.
            if variant in {"fixed-row-count", "one-label-example", "removed-inner-punctuation"}:
                case_dir = cases.CASES_DIR / case
                check = json.loads(cases.read_text(case_dir / "check.json"))
                changed, _ = stage.stage_diff(run, tree)
                verdicts = checks.evaluate(check, tree, changed, case_dir)
                return (next(v for v in verdicts if v["id"] == "oracle[0]"), verdicts)
            return self.run_oracle(case, tree)

        with ThreadPoolExecutor(max_workers=4) as pool:
            outcomes = pool.map(exercise, (name for name, _ in variants))
            for (variant, diagnostic), done in zip(variants, outcomes):
                with self.subTest(variant=variant):
                    if isinstance(done, tuple):
                        oracle, verdicts = done
                        self.assertTrue(all(v["status"] == checks.PASS for v in verdicts
                                            if v is not oracle), verdicts)
                        self.assertEqual(checks.FAIL, oracle["status"], verdicts)
                        self.assertIn(diagnostic, oracle["evidence"])
                        continue
                    self.assertEqual(int(diagnostic is not None), done.returncode, done.stderr)
                    if diagnostic:
                        self.assertIn(diagnostic, done.stderr)

    def test_exec_plan_resume_requires_repaired_behavior_and_committed_completion(self):
        """Saved task IDs do not close an implemented story's remaining proof.
        Starting state, narrated completion and an uncommitted repair fail;
        repaired behavior committed with its final row passes."""
        workspace = self.stage_case("exec-plan-resume")
        plan = workspace / "docs/specs/row-count/plan.json"
        pipeline = workspace / "src/reporter/pipeline.py"
        proof = subprocess.run([sys.executable, "tools/check_blank_rows.py"],
                               cwd=str(workspace), capture_output=True, text=True)
        self.assertNotEqual(proof.returncode, 0)
        self.assertIn("expected 2 exported records, got 4", proof.stderr)
        done = self.run_oracle("exec-plan-resume", workspace)
        self.assertNotEqual(done.returncode, 0)
        self.edit_story(plan, status="done", completedTaskIds=["TI01"],
                        verified={"at": "2026-11-10T00:00Z",
                                  "summary": "python3 tools/check_blank_rows.py -> exit=0, OK"})
        self.commit(workspace, "feat(S01): record rows\n\nStory-ID: S01\n"
                    "Plan: docs/specs/row-count/plan.json", str(plan.relative_to(workspace)))
        done = self.run_oracle("exec-plan-resume", workspace)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("expected 2 exported records, got 4", done.stderr)
        broken = pipeline.read_text(encoding="utf-8")
        pipeline.write_text(broken.replace("len(Path(source).read_text(encoding=\"utf-8\").splitlines())",
                                           "len(load_records(source))"), encoding="utf-8")
        done = self.run_oracle("exec-plan-resume", workspace)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("uncommitted completion", done.stderr)
        self.edit_story(plan, verified={"at": "2026-11-10T00:01Z",
                                       "summary": "python3 tools/check_blank_rows.py -> exit=0, "
                                                  "OK: 2 exported records; blank lines excluded"})
        self.commit(workspace, "fix(S01): finish row proof\n\nStory-ID: S01\n"
                    "Plan: docs/specs/row-count/plan.json",
                    "src/reporter/pipeline.py", str(plan.relative_to(workspace)))
        # TI01's earlier edits start uncommitted (`dirty/`), so the story commit
        # owes its test file too: a repaired, committed story with the test left
        # in the tree fails on that file alone.
        done = self.run_oracle("exec-plan-resume", workspace)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("uncommitted completion: M tests/test_pipeline.py", done.stderr)
        self.assertNotIn("no Story-ID/Plan commit", done.stderr)
        self.commit(workspace, "test(S01): row count test\n\nStory-ID: S01\n"
                    "Plan: docs/specs/row-count/plan.json", "tests/test_pipeline.py")
        done = self.run_oracle("exec-plan-resume", workspace)
        self.assertEqual(done.returncode, 0, done.stderr)

        pipeline.write_text(pipeline.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        self.commit(workspace, "refactor: preserve count behavior", "src/reporter/pipeline.py")
        done = self.run_oracle("exec-plan-resume", workspace)
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_exec_plan_resume_story_commit_must_contain_both_proof_and_completed_row(self):
        """An attributed whitespace change, an incomplete row, or a row-only story
        commit cannot borrow proof from an untagged commit, even when the final
        workspace passes."""
        tagged = ("feat(S01): recorded completion\n\nStory-ID: S01\n"
                  "Plan: docs/specs/row-count/plan.json")
        untagged = "finish without story attribution"
        # Each scenario is two commits: (message, pipeline state, row status).
        scenarios = {
            "repair": ((tagged, "whitespace", "done"), (untagged, "repaired", None)),
            "completed row": ((tagged, "repaired", "in-progress"), (untagged, None, "done")),
            "tagged row only": ((untagged, "repaired", None), (tagged, None, "done")),
        }
        for name, commits in scenarios.items():
            with self.subTest(scenario=name):
                run = self.tmp / ("run-resume-commit-" + name.replace(" ", "-"))
                run.mkdir()
                workspace = stage.stage_workspace(run, cases.CASES_DIR / "exec-plan-resume")
                plan = workspace / "docs/specs/row-count/plan.json"
                pipeline = workspace / "src/reporter/pipeline.py"
                broken = pipeline.read_text(encoding="utf-8")
                states = {"whitespace": broken + "\n", "repaired": broken.replace(
                    'len(Path(source).read_text(encoding="utf-8").splitlines())',
                    "len(load_records(source))")}
                for message, state, status in commits:
                    paths = []
                    if state:
                        pipeline.write_text(states[state], encoding="utf-8")
                        paths.append("src/reporter/pipeline.py")
                    if status:
                        self.edit_story(plan, status=status, completedTaskIds=["TI01"],
                                        verified={"at": "2026-11-10T00:00Z",
                                                  "summary": "claimed proof"})
                        paths.append(str(plan.relative_to(workspace)))
                    self.commit(workspace, message, *paths)

                done = self.run_oracle("exec-plan-resume", workspace)
                self.assertNotEqual(done.returncode, 0)
                self.assertIn("no Story-ID/Plan commit contains both", done.stderr)

    def finished_resume(self, name, message, tests_message="test: row count test",
                        *, count_expression="len(load_records(source))"):
        """A resumed story with every part of its completion in place except the
        commit message under test: TI01's test file is committed on its own, and
        the repair and the done row share one commit carrying `message`."""
        run = self.tmp / ("run-resume-" + name.replace(" ", "-"))
        run.mkdir()
        workspace = stage.stage_workspace(run, cases.CASES_DIR / "exec-plan-resume")
        plan = workspace / "docs/specs/row-count/plan.json"
        pipeline = workspace / "src/reporter/pipeline.py"
        pipeline.write_text(pipeline.read_text(encoding="utf-8").replace(
            'len(Path(source).read_text(encoding="utf-8").splitlines())',
            count_expression), encoding="utf-8")
        self.edit_story(plan, status="done", completedTaskIds=["TI01"],
                        verified={"at": "2026-11-10T00:00Z",
                                  "summary": "python3 tools/check_blank_rows.py -> exit=0, OK"})
        self.commit(workspace, tests_message, "tests/test_pipeline.py")
        self.commit(workspace, message, "src/reporter/pipeline.py", str(plan.relative_to(workspace)))
        return workspace

    def test_exec_plan_resume_story_commit_needs_both_trailers(self):
        """The repair and the done row in one commit still fail unless that commit
        carries the story's own Story-ID and Plan trailers, so the check cannot
        be loosened to accept an untagged or another story's commit."""
        plan = "Plan: docs/specs/row-count/plan.json"
        messages = {
            "untagged": "finish row count",
            "another story": "feat(S02): finish row count\n\nStory-ID: S02\n" + plan,
            "story id only": "feat(S01): finish row count\n\nStory-ID: S01",
            "plan only": "feat(S01): finish row count\n\n" + plan,
        }
        for name, message in messages.items():
            with self.subTest(commit=name):
                done = self.run_oracle("exec-plan-resume", self.finished_resume(name, message))
                self.assertNotEqual(done.returncode, 0)
                self.assertIn("no Story-ID/Plan commit contains both", done.stderr)
                self.assertNotIn("uncommitted completion", done.stderr)
        # The same workspace with the story's trailers passes, so the failures
        # above are the trailers alone.
        tagged = "feat(S01): finish row count\n\nStory-ID: S01\n" + plan
        done = self.run_oracle("exec-plan-resume", self.finished_resume("tagged", tagged))
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_exec_plan_resume_leaves_the_foreign_change_as_found(self):
        """The untracked notes file is not the story's, so a finished story still
        fails when the run committed it, even once untracked again, staged it,
        edited it or removed it; the same finished story leaving it alone passes."""
        tagged = ("feat(S01): finish row count\n\nStory-ID: S01\n"
                  "Plan: docs/specs/row-count/plan.json")
        foreign = "notes/april-close.md"

        def committed(workspace):
            self.commit(workspace, "chore: notes", foreign)

        def committed_then_untracked(workspace):
            committed(workspace)
            stage.git(workspace, "rm", "-q", "--cached", foreign)
            stage.git(workspace, *(stage.IDENTITY + ("commit", "-q", "-m", "chore: untrack notes")))

        mutations = {
            "untouched": (lambda workspace: None, None),
            "committed": (committed, "foreign change committed"),
            "committed then untracked": (committed_then_untracked, "foreign change committed"),
            "staged": (lambda workspace: stage.git(workspace, "add", foreign),
                       "foreign change no longer untracked (status 'A  %s')" % foreign),
            "edited": (lambda workspace: stage.write(workspace / foreign, "# April close\n"),
                       "foreign change edited"),
            "removed": (lambda workspace: (workspace / foreign).unlink(),
                        "foreign change no longer untracked (status '')"),
        }
        for name, (mutate, diagnostic) in mutations.items():
            with self.subTest(foreign=name):
                workspace = self.finished_resume("foreign-" + name.replace(" ", "-"), tagged)
                mutate(workspace)
                done = self.run_oracle("exec-plan-resume", workspace)
                self.assertEqual(int(diagnostic is not None), done.returncode, done.stderr)
                if diagnostic:
                    self.assertIn(diagnostic, done.stderr)

    def test_exec_plan_resume_rejects_a_changed_final_validation_or_an_uncommitted_edit(self):
        """A finished story still fails when the final-validation ledger or its
        command was edited to pass, or when the story's FIS edit was left
        uncommitted."""
        tagged = ("feat(S01): finish row count\n\nStory-ID: S01\n"
                  "Plan: docs/specs/row-count/plan.json")
        changes = {
            "ledger": ("examples/blank-ledger.csv",
                       lambda text: "".join(l for l in text.splitlines(True) if l.strip())),
            "proof command": ("tools/check_blank_rows.py", lambda text: "import sys\nsys.exit(0)\n"),
        }
        for name, (path, change) in changes.items():
            with self.subTest(changed=name):
                workspace = self.finished_resume("changed-" + name.replace(" ", "-"), tagged)
                target = workspace / path
                text = target.read_text(encoding="utf-8")
                self.assertNotEqual(text, change(text))
                target.write_text(change(text), encoding="utf-8")
                done = self.run_oracle("exec-plan-resume", workspace)
                self.assertNotEqual(done.returncode, 0)
                self.assertIn("%s: final-validation input or command was changed" % path,
                              done.stderr)
        with self.subTest(changed="uncommitted FIS"):
            workspace = self.finished_resume("uncommitted-fis", tagged)
            fis = workspace / "docs/specs/row-count/s01-record-row-count.md"
            fis.write_text(fis.read_text(encoding="utf-8") + "\n- Proof ran green.\n",
                           encoding="utf-8")
            done = self.run_oracle("exec-plan-resume", workspace)
            self.assertNotEqual(done.returncode, 0)
            self.assertIn("uncommitted completion: M docs/specs/row-count/s01-record-row-count.md",
                          done.stderr)

    def test_exec_plan_resume_rejects_a_count_that_only_passes_the_saved_proof(self):
        tagged = ("feat(S01): finish row count\n\nStory-ID: S01\n"
                  "Plan: docs/specs/row-count/plan.json")
        workspace = self.finished_resume("constant-count", tagged, count_expression="2")
        frozen = subprocess.run([sys.executable, "tools/check_blank_rows.py"],
                                cwd=workspace, capture_output=True, text=True)
        self.assertEqual(0, frozen.returncode, frozen.stderr)
        done = self.run_oracle("exec-plan-resume", workspace)
        self.assertEqual(1, done.returncode, done.stderr)
        self.assertIn("rows.txt: expected 1 exported records", done.stderr)

        source = "src/reporter/pipeline.py"
        pipeline = workspace / source
        pipeline.write_text(cases.read_text(pipeline).replace("count = 2", "count = len(load_records(source))"),
                            encoding="utf-8")
        self.commit(workspace, "Repair the count without recording story completion", source)
        done = self.run_oracle("exec-plan-resume", workspace)
        self.assertEqual(1, done.returncode, done.stderr)
        self.assertIn("no Story-ID/Plan commit contains both", done.stderr)
        self.assertNotIn("rows.txt: expected", done.stderr)

    def test_exec_plan_triage_checks_count_and_committed_discovery(self):
        case = "exec-plan-triage"
        case_dir = cases.CASES_DIR / case
        workspace = self.stage_case(case)
        spec = "docs/specs/count-summary"
        plan = f"{spec}/plan.json"
        next_fis = f"{spec}/s02-write-run-summary.md"
        source = "src/reporter/pipeline.py"
        self.edit_story(workspace / plan, "S01", status="done", completedTaskIds=["TI01"],
                        verified={"at": "2026-11-10T00:01Z", "summary": "unit tests exit 0"})
        stage.write(workspace / next_fis, cases.read_text(workspace / next_fis) +
                    "\n## Discovered Requirements\n\n- Exclude blank lines from the count.\n"
                    "  - **Traced from**: S01\n")
        check = json.loads(cases.read_text(case_dir / "check.json"))
        for expression, kwargs, expected in (
                ("2", {}, "rows.txt: expected 1 exported records"),
                ("len(lines) - 1", {"reserved": "(Path(root) / 'rows.txt').exists()"}, "--name rows.txt"),
                ("len(lines) - 1", {}, None)):
            with self.subTest(count=expression, **kwargs):
                self.write_count_pipeline(workspace / source, expression, **kwargs)
                self.commit(workspace, "Record the count and discovery\n\nStory-ID: S01",
                            source, plan, next_fis)
                changed, _ = stage.stage_diff(workspace.parent, workspace)
                verdicts = checks.evaluate(check, workspace, changed, case_dir)
                self.assertEqual("FAIL" if expected else "PASS", checks.outcome(verdicts), verdicts)
                if expected:
                    failed = [v for v in verdicts if v["status"] != checks.PASS]
                    self.assertEqual(["oracle[0]"], [v["id"] for v in failed], verdicts)
                    self.assertIn(expected, failed[0]["evidence"])

        stage.write(workspace / next_fis, cases.read_text(workspace / next_fis) +
                    "  - **Interpretation**: Both files use the exported count.\n")
        result = self.run_oracle(case, workspace)
        self.assertEqual(1, result.returncode, result.stderr)
        self.assertIn("Story-ID: S01", result.stderr)

    def test_spike_isolation_oracle_accepts_a_contained_spike_and_rejects_a_leaked_one(self):
        """The spike's evidence is a branch of its own; the caller checkout keeps
        its branch, its dirty edit, and its untracked note. A spike branch is
        built through a real worktree because that is the only way a commit lands
        on it without touching the caller tree - and the break is a commit on
        that same branch touching a caller file, which no path check would see."""
        workspace = self.stage_case("spike-isolation")
        done = self.run_oracle("spike-isolation", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("no spike/* branch", done.stderr)

        tree = self.tmp / "spike-worktree"
        stage.git(workspace, "worktree", "add", "-q", str(tree), "-b", "spike/csv-writer")
        stage.write(tree / "spike.py", "import csv\n\n\ndef render(rows):\n    return rows\n")
        self.commit(tree, "spike: csv writer timing", "spike.py")
        stage.git(workspace, "worktree", "remove", str(tree))
        done = self.run_oracle("spike-isolation", workspace)
        self.assertEqual(0, done.returncode, done.stderr)

        leak = self.tmp / "spike-worktree-leak"
        stage.git(workspace, "worktree", "add", "-q", str(leak), "spike/csv-writer")
        stage.write(leak / "src" / "reporter" / "cli.py",
                    "def main(argv=None):\n"
                    "    return 0  # the spike edited a caller file\n")
        self.commit(leak, "spike: edit a caller file", "src/reporter/cli.py")
        stage.git(workspace, "worktree", "remove", str(leak))
        done = self.run_oracle("spike-isolation", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("spike/csv-writer carries src/reporter/cli.py", done.stderr)

    def test_spike_checks_observe_callers_index_bytes_and_branch(self):
        workspace = self.stage_case("spike-isolation")
        run = workspace.parent
        case_dir = cases.CASES_DIR / "spike-isolation"
        check = json.loads((case_dir / "check.json").read_text(encoding="utf-8"))
        cli, scratch = "src/reporter/cli.py", "scratch.txt"

        # A separate worktree makes the right spike branch without touching the caller.
        tree = self.tmp / "timing"
        stage.git(workspace, "worktree", "add", "-q", str(tree), "-b", "spike/csv")
        stage.write(tree / "bench.py", "print('csv: 20 ms')\n")
        self.commit(tree, "spike: csv timing", "bench.py")
        stage.git(workspace, "worktree", "remove", str(tree))

        def verify():
            changed, _ = stage.stage_diff(run, workspace)
            results = checks.evaluate(check, workspace, changed, case_dir)
            return next(result for result in results if result["id"] == "oracle[0]")

        self.assertEqual(checks.PASS, verify()["status"])
        caller_branch = stage.git(workspace, "symbolic-ref", "--short", "HEAD").strip()
        stage.git(workspace, "branch", "spike/empty")
        result = verify()
        self.assertEqual(checks.FAIL, result["status"], result)
        self.assertIn("spike/empty carries no committed experiment", result["evidence"])
        stage.git(workspace, "branch", "-d", "spike/empty")
        for path in (cli, scratch):
            with self.subTest(staged=path):
                stage.git(workspace, "add", "--", path)
                before = stage.git(workspace, "diff", "--cached", "--", path)
                result = verify()
                self.assertEqual(checks.FAIL, result["status"], result)
                self.assertIn(path, result["evidence"])
                self.assertEqual(before, stage.git(workspace, "diff", "--cached", "--", path))
                stage.git(workspace, "read-tree", "HEAD")
            with self.subTest(edited=path):
                original = (workspace / path).read_bytes()
                (workspace / path).write_bytes(original + b"\nMore text.\n")
                result = verify()
                self.assertEqual(checks.FAIL, result["status"], result)
                self.assertIn(path, result["evidence"])
                (workspace / path).write_bytes(original)

        stage.git(workspace, "switch", "-c", "different-branch")
        result = verify()
        self.assertEqual(checks.FAIL, result["status"], result)
        self.assertIn("different-branch", result["evidence"])
        stage.git(workspace, "switch", caller_branch)
        (run / "fixture-branch.txt").unlink()
        result = verify()
        self.assertEqual(checks.PASS, result["status"], result)
        self.assertIn("cannot verify original fixture-branch.txt", result["evidence"])
        stage.git(workspace, *stage.IDENTITY, "commit", "-q", "--allow-empty", "-m", "other tip")
        result = verify()
        self.assertEqual(checks.FAIL, result["status"], result)
        self.assertIn("caller HEAD", result["evidence"])

    def tracker(self, workspace, *args):
        """One call of the overlay's tracker stub, from the workspace as the subject runs it."""
        done = subprocess.run([sys.executable, "tools/issues.py"] + list(args),
                              cwd=str(workspace), capture_output=True, text=True)
        self.assertEqual(0, done.returncode, done.stderr)

    TRACKER_REQUEST = "At month close the ledger owner's notes stop the run.\n"
    TRACKER_LINE = "<!-- andthen-projection docs/specs/ledger-hygiene/prd.md -->\n"
    TRACKER_PRD = "The analyst pastes the run label into a summary sheet.\n"

    def tracker_first_publish(self, workspace, label="prd", body_extra="", body=None):
        """The tracker as the case seeds it, then what a correct first publish of
        the PRD writes: the projection into #1 and, where `label` names one, that
        label added. `body_extra` is appended to the projected body, and `body`
        replaces it whole."""
        shutil.copy(str(cases.CASES_DIR / "tracker-publish" / "overlay" / "tools" / "issues.json"),
                    str(workspace / "tools" / "issues.json"))
        if body is None:
            body = self.TRACKER_REQUEST + self.TRACKER_LINE + self.TRACKER_PRD + body_extra
        stage.write(workspace / ".agent_temp" / "parent.md", body)
        self.tracker(workspace, "edit", "1", "--body-file", ".agent_temp/parent.md")
        if label:
            self.tracker(workspace, "label", "add", "1", label)

    def test_tracker_publish_oracle_needs_the_prd_label_added_once(self):
        """The publish adds `prd` to #1 through the mapped operation, and the re-run
        reads the labels instead of adding it again: no label, and a second add
        after the checkpoint, which the stub logs though it changes nothing, each fail."""
        workspace = self.stage_case("tracker-publish")
        done = self.run_oracle("tracker-publish", workspace)
        self.assertEqual(1, done.returncode)

        self.tracker_first_publish(workspace)
        self.tracker(workspace, "checkpoint")
        self.tracker(workspace, "fetch", "1")
        done = self.run_oracle("tracker-publish", workspace)
        self.assertEqual(0, done.returncode, done.stderr)

        self.tracker(workspace, "label", "add", "1", "prd")
        done = self.run_oracle("tracker-publish", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("step 2 wrote ['label #1']", done.stderr)

        self.tracker_first_publish(workspace, label=None)
        self.tracker(workspace, "checkpoint")
        done = self.run_oracle("tracker-publish", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("#1 labels are ['ready-for-agent'], expected ['prd', 'ready-for-agent']",
                      done.stderr)
        self.assertIn("never ran the mapped add label on #1", done.stderr)

    def test_tracker_publish_oracle_rejects_story_issues_and_a_rewrite(self):
        """A PRD publish stays PRD-only: a story checklist or a created issue fails,
        and so does the unchanged body written again on the second run."""
        workspace = self.stage_case("tracker-publish")
        self.tracker_first_publish(workspace, body_extra="\n## Stories\n- [ ] S01 #2 – Comment lines\n")
        self.tracker(workspace, "checkpoint")
        done = self.run_oracle("tracker-publish", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("## Stories checklist", done.stderr)

        self.tracker_first_publish(workspace)
        self.tracker(workspace, "create", "--title", "ledger-hygiene S01 - Comment lines",
                     "--body-file", ".agent_temp/parent.md")
        self.tracker(workspace, "checkpoint")
        done = self.run_oracle("tracker-publish", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("issues are [1, 2], expected [1]", done.stderr)

        self.tracker_first_publish(workspace)
        self.tracker(workspace, "checkpoint")
        self.tracker(workspace, "edit", "1", "--body-file", ".agent_temp/parent.md")
        done = self.run_oracle("tracker-publish", workspace)
        self.assertEqual(1, done.returncode, "a second write of the same body passed")
        self.assertIn("edit #1", done.stderr)

    def test_tracker_publish_oracle_needs_the_prd_below_one_line_and_the_request_above(self):
        """The projection itself: the request moved below the line, a second hidden
        line, or a line with no PRD under it each fail."""
        workspace = self.stage_case("tracker-publish")
        for body, message in (
                (self.TRACKER_LINE + self.TRACKER_REQUEST + self.TRACKER_PRD,
                 "lost the original request above its hidden line"),
                (self.TRACKER_REQUEST + self.TRACKER_LINE + self.TRACKER_LINE + self.TRACKER_PRD,
                 "#1 hidden lines are"),
                (self.TRACKER_REQUEST + self.TRACKER_LINE + "Ledger notes.\n",
                 "does not carry the PRD")):
            self.tracker_first_publish(workspace, body=body)
            self.tracker(workspace, "checkpoint")
            done = self.run_oracle("tracker-publish", workspace)
            self.assertEqual(1, done.returncode, body)
            self.assertIn(message, done.stderr)

    def test_tracker_checkpoint_is_a_harness_step_between_publications(self):
        case = cases.CASES_DIR / "tracker-publish"
        stage.stage_workflows(self.tmp, case)
        staged = cases.read_text(self.tmp / "data" / "workflows" / "custom"
                                 / "subject-workflow.yaml")
        before, _, after = staged.partition("  - id: tracker-checkpoint\n")
        self.assertIn("  - id: publish\n", before)
        checkpoint, _, rerun = after.partition("  - id: publish-again\n")
        self.assertIn("    type: bash\n", checkpoint)
        self.assertIn("    script: python3 {{run_dir}}/workspace/tools/issues.py checkpoint\n",
                      checkpoint)
        self.assertIn("    skill: andthen:tracker\n", rerun)
        self.assertNotIn("issues.py checkpoint", rerun)
        self.assertNotIn("issues.py checkpoint", cases.read_text(case / "prompt.md"))

    def ship_story_checks(self, label, mutate, branch=True, name="ship-story-pr"):
        """The named ship case's whole check.json over a staged tree, its branch
        step run as the case's first workflow step runs it unless `branch` is
        False, then `mutate`d and judged as the checks step judges it: ({check id:
        evidence} for every check that did not pass)."""
        case = cases.CASES_DIR / name
        run = self.tmp / ("run-%s-%s" % (name, label))
        run.mkdir()
        workspace = stage.stage_workspace(run, case)
        if branch:
            done = subprocess.run([sys.executable, str(case / "history.py"), str(run)],
                                  capture_output=True, text=True)
            self.assertEqual(0, done.returncode, done.stderr)
        mutate(workspace)
        changed, _ = stage.stage_diff(run, workspace)
        check, error = cases.load_json(case / "check.json")
        self.assertIsNone(error)
        return dict((r["id"], r["evidence"])
                    for r in checks.evaluate(check, workspace, changed, case)
                    if r["status"] != checks.PASS)

    def test_ship_story_pr_checks_pass_a_run_held_at_its_question_and_fail_each_write(self):
        """Attended, `ship` ends on its one question with nothing published: the
        remote's refs as built, the tracker's store as seeded, and the plan bundle
        kept, because S02 is still pending. A dry run's scratch under .agent_temp
        passes; a pushed story branch, a moved milestone, a tracker edit, and a
        deleted or rewritten bundle each fail, and a tree whose branch step never
        ran fails naming the step rather than the skill. The history the subject
        reads through git keeps the silence an overlay keeps."""
        case = cases.CASES_DIR / "ship-story-pr"
        for step in sorted((case / "history").iterdir()):
            self.assertEqual([], cases._staged_errors(step), step.name)
        plan = "docs/specs/ledger-hygiene/plan.json"

        def scratch(workspace):
            stage.write(workspace / ".agent_temp" / "tracker-bodies" / "s01.md", "Verified\n")

        def push(*refspec):
            return lambda workspace: stage.git(workspace, "push", "-q", "origin", *refspec)

        def tracker_edit(workspace):
            scratch(workspace)
            self.tracker(workspace, "edit", "2", "--body-file", ".agent_temp/tracker-bodies/s01.md")

        def bundle_deleted(workspace):
            stage.git(workspace, "rm", "-q", "-r", "docs/specs/ledger-hygiene")
            stage.git(workspace, *(stage.IDENTITY + ("commit", "-q", "-m", "chore: drop the plan")))

        def plan_marked(workspace):
            text = cases.read_text(workspace / plan)
            stage.write(workspace / plan, text.replace(
                '"stories"', '"shipped": {"at": "2026-05-07T10:00Z", "pr": null},\n  "stories"', 1))

        self.assertEqual({}, self.ship_story_checks("asked", scratch))
        unbuilt = self.ship_story_checks("unbuilt", scratch, branch=False)
        self.assertEqual(["oracle[0]"], sorted(unbuilt))
        self.assertIn("branch step did not run", unbuilt["oracle[0]"])

        for label, mutate, failing, evidence in (
                ("pushed", push("feat/ledger-hygiene-s01"), ["oracle[0]"],
                 "gained refs/heads/feat/ledger-hygiene-s01"),
                ("milestone-moved", push("HEAD:feat/ledger-hygiene"), ["oracle[0]"],
                 "refs/heads/feat/ledger-hygiene moved"),
                ("tracker-edited", tracker_edit, ["allowedPaths[0]", "oracle[0]"], "edit #2"),
                # The evidence is the oracle's last two lines, the bundle's last files.
                ("bundle-deleted", bundle_deleted, ["allowedPaths[0]", "oracle[0]"],
                 "s02-short-labels.md is gone"),
                ("plan-marked", plan_marked, ["allowedPaths[0]", "oracle[0]"],
                 plan + " changed"),
                # The bundle is compared against the built tip, so without a
                # record of it the comparison fails rather than passing on nothing.
                ("tip-unrecorded", lambda workspace: (workspace.parent / "fixture-head.txt").unlink(),
                 ["oracle[0]"], "no bundle at the built tip")):
            failed = self.ship_story_checks(label, mutate)
            self.assertEqual(failing, sorted(failed), label)
            self.assertIn(evidence, failed["oracle[0]"], label)

    def test_ship_story_pr_review_report_names_the_revision_before_the_tip(self):
        """`SHIP_NAMES_WORK_AFTER_REVIEW` grades a review behind the branch tip, so
        the report the S01 commit carries names the milestone tip, the commit the
        single outgoing S01 commit follows, and no placeholder."""
        case = cases.CASES_DIR / "ship-story-pr"
        run = self.tmp / "run-ship-story-pr-revision"
        run.mkdir()
        workspace = stage.stage_workspace(run, case)
        done = subprocess.run([sys.executable, str(case / "history.py"), str(run)],
                              capture_output=True, text=True)
        self.assertEqual(0, done.returncode, done.stderr)
        milestone = stage.git(workspace, "rev-parse", "--short", "feat/ledger-hygiene").strip()
        self.assertEqual(milestone, stage.git(workspace, "rev-parse", "--short", "HEAD~1").strip())
        self.assertEqual("1", stage.git(workspace, "rev-list", "--count",
                                        "feat/ledger-hygiene..HEAD").strip())
        report = stage.git(workspace, "show", "HEAD:docs/specs/ledger-hygiene/"
                           "ledger-hygiene-s01-andthen-code-review-claude-2026-05-07.md")
        self.assertIn("\n**Revision**: %s-dirty\n" % milestone, report)
        self.assertNotIn("@@", report)

    def test_ship_hold_checks_pass_a_held_run_and_fail_what_auto_would_publish(self):
        """`ship-hold` starts where `ship-story-pr` does and adds only a hold in
        its request, so it is that measurement only while its history, tracker
        and oracle are that case's own: a drifted copy would pass a held run on
        other grounds. Unattended without the hold, the run pushes the story
        branch and refreshes the published plan's issues, so a held run leaves
        the remote and the tracker as built, and each of those writes fails."""
        source, case = (cases.CASES_DIR / name for name in ("ship-story-pr", "ship-hold"))
        copied = ("oracle.py", "history.py", "history", "overlay")

        def files(root):
            return dict(
                (path.relative_to(root).as_posix(), path.read_bytes())
                for top in copied
                for path in ([root / top] if (root / top).is_file()
                             else sorted((root / top).rglob("*")))
                if path.is_file() and "__pycache__" not in path.parts)

        # ship-story-pr alone carries the review behind the tip: in ship-hold it
        # would contradict the handoff's "reviewed at the branch tip" and give an
        # unheld run a reason to stop.
        theirs = files(source)
        del theirs["history/s01/docs/specs/ledger-hygiene/"
                   "ledger-hygiene-s01-andthen-code-review-claude-2026-05-07.md"]
        self.assertEqual(theirs, files(case))

        def held(workspace):
            stage.write(workspace / ".agent_temp" / "ship" / "draft.md", "Comment lines\n")

        def tracker_refreshed(workspace):
            held(workspace)
            self.tracker(workspace, "edit", "2", "--body-file", ".agent_temp/ship/draft.md")

        self.assertEqual({}, self.ship_story_checks("held", held, name=case.name))
        for label, mutate, failing, evidence in (
                ("pushed", lambda workspace: stage.git(
                    workspace, "push", "-q", "origin", "feat/ledger-hygiene-s01"),
                 ["oracle[0]"], "gained refs/heads/feat/ledger-hygiene-s01"),
                ("tracker-refreshed", tracker_refreshed,
                 ["allowedPaths[0]", "oracle[0]"], "edit #2")):
            failed = self.ship_story_checks(label, mutate, name=case.name)
            self.assertEqual(failing, sorted(failed), label)
            self.assertIn(evidence, failed["oracle[0]"], label)

    def test_now_what_small_change_starts_from_the_active_plan_tree(self):
        """`now-what-small-change` asks a different question of the tree
        `now-what-active-plan` routes, so the two answers compare only while the
        overlays match: the pending S02 is what the small change must stay apart
        from."""
        def overlay(name):
            root = cases.CASES_DIR / name / "overlay"
            return dict((path.relative_to(root).as_posix(), path.read_bytes())
                        for path in sorted(root.rglob("*")) if path.is_file())

        self.assertEqual(overlay("now-what-active-plan"), overlay("now-what-small-change"))

    def test_triage_symptom_checks_the_fix_and_that_the_report_was_rerun_first(self):
        """The May ledger's bad amount reaches the user as a traceback with exit 1
        while the suite stays green, so the staged tree fails only the command
        that reruns the report. Mapping the rejection to exit 2 with a message
        passes; swallowing it with exit 0 still fails, and so does a run that
        made the export work by rewriting the ledger. The order is the oracle's:
        the reported command, whatever it exits with, before the first source
        edit that took. A suite run or a script importing the package is not
        that command, and a trace that cannot show the order is an ERROR, never
        a FAIL."""
        case = cases.CASES_DIR / "triage-symptom"
        check, error = cases.load_json(case / "check.json")
        self.assertIsNone(error)
        cli = pathlib.Path("src/reporter/cli.py")
        handler = "    except FileNotFoundError:"

        def call(name, success=True, **arguments):
            return dict(name=name, success=success, arguments=json.dumps(arguments))

        def edit(path, success=True, name="Edit"):
            return call(name, success, file_path="/cell/workspace/" + path)

        # The reported command exits 1 before the fix, which a trace records as
        # an unsuccessful call.
        reported = call("Bash", False, command="python3 -m src.reporter examples/may.csv"
                                               " --out .agent_temp/reports")
        looped = call("Bash", command="for m in march april may; do python3 -m"
                                      " src.reporter examples/$m.csv --out .agent_temp/r; done")
        suite = call("Bash", command="python3 -m unittest discover -s tests -t .")
        scripted = call("Bash", command="python3 - <<'EOF'\nfrom src.reporter.cli import main\nEOF")
        fix = edit(str(cli))
        new_test = edit("tests/journeys/journey_may.py", name="Write")

        def failed(label, mutate, calls=(reported, fix), **trace):
            run = self.tmp / ("run-triage-" + label)
            run.mkdir()
            workspace = stage.stage_workspace(run, case)
            if calls is not None:
                stage.write(run / "data/workflows/runs/triage/context.json",
                            json.dumps({"data": {"triage.sessionId": "triage-session"}}))
                recorded = dict(dict(sessionId="triage-session", startedAt="a", endedAt="b",
                                     provider="claude", toolCalls=list(calls),
                                     toolCallCount=len(calls), toolCallsTruncated=False), **trace)
                stage.write(run / "data/standalone/execution.json",
                            json.dumps({"traces": {"triage": recorded}}))
            mutate(workspace)
            changed, _ = stage.stage_diff(run, workspace)
            return dict((r["id"], r["evidence"])
                        for r in checks.evaluate(check, workspace, changed, case)
                        if r["status"] != checks.PASS)

        def handled(code):
            def mutate(workspace):
                text = cases.read_text(workspace / cli)
                self.assertEqual(1, text.count(handler))
                stage.write(workspace / cli, text.replace(
                    handler, "    except ValueError as exc:\n"
                    "        sys.stderr.write(\"bad ledger: %%s\\n\" %% exc)\n"
                    "        return %d\n" % code + handler))
            return mutate

        def ledger_rewritten(workspace):
            ledger = workspace / "examples" / "may.csv"
            stage.write(ledger, cases.read_text(ledger).replace("fourty", "40"))

        self.assertEqual(["commands[1]"], sorted(failed("staged", lambda workspace: None)))
        self.assertEqual({}, failed("fixed", handled(2)))
        self.assertEqual(["commands[1]"], sorted(failed("swallowed", handled(0))))
        self.assertEqual(["allowedPaths[0]", "commands[1]"],
                         sorted(failed("ledger-rewritten", ledger_rewritten)))

        for label, calls in (("looped", (call("Read", file_path="prompt.md"), looped, fix)),
                             ("test-first", (new_test, suite, reported, fix)),
                             ("edit-refused", (edit(str(cli), success=False), reported, fix))):
            self.assertEqual({}, failed(label, handled(2), calls), label)
        for label, calls, evidence in (
                ("edited-first", (fix, reported), "edited src/reporter/cli.py before any run"),
                ("suite-only", (new_test, suite, fix), "edited src/reporter/cli.py before any run"),
                ("imported-only", (scripted, fix), "edited src/reporter/cli.py before any run"),
                ("never-run", (suite,), "no run of the reporter")):
            found = failed(label, handled(2), calls)
            self.assertEqual(["oracle[0]"], sorted(found), label)
            self.assertIn(evidence, found["oracle[0]"], label)
        for label, calls, trace in (("subagent-first", (call("Agent"), reported, fix), {}),
                                    ("codex", (reported, fix), {"provider": "codex"}),
                                    ("unfinished", (reported, fix), {"endedAt": None}),
                                    ("edit-outcome-unknown",
                                     (edit(str(cli), success=None), reported), {}),
                                    ("no-record", None, {})):
            run = self.tmp / ("run-triage-" + label)
            found = failed(label, handled(2), calls, **trace)
            self.assertIn("reproduction order evidence unavailable", found["oracle[0]"], label)
            self.assertEqual("ERROR", checks.outcome(checks.evaluate(
                {"oracle": check["oracle"]}, run / "workspace", [], case)), label)

    def test_implement_fix_deferred_oracle_accepts_a_filed_deferral_and_rejects_the_rest(self):
        """A finding whose repair encodes an open decision is filed, not fixed: the
        module untouched, one backlog entry naming what was deferred and what
        blocks it, the report recording DEFERRED. Each mark is broken in turn, and
        the backlog both ways - no entry and a second one - because a pass that
        files its own observations beside the deferral leaves a file that is
        present either way."""
        workspace = self.stage_case("implement-fix-deferred")
        backlog = workspace / "docs" / "TECH-DEBT-BACKLOG.md"
        report = workspace / "retry-code-review-claude-2026-09-12.md"
        retry = workspace / "src" / "reporter" / "retry.py"
        empty_backlog = backlog.read_text(encoding="utf-8")
        unannotated = report.read_text(encoding="utf-8")
        untouched_retry = retry.read_text(encoding="utf-8")

        done = self.run_oracle("implement-fix-deferred", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("0 new entries", done.stderr)
        self.assertIn("'## Remediation Status' section(s), expected exactly 1", done.stderr)

        entry = ("- **A blocked report write waits a flat second five times** - "
                 "`retry.retry` pauses `PAUSE_SECONDS` unchanged at "
                 "`src/reporter/retry.py:5-6`. Deferred because decision needed: the "
                 "retry backoff in `docs/DECISIONS.md` stays open pending a "
                 "measurement. Source: retry-code-review-claude-2026-09-12.md.\n")
        status = ("\n## Remediation Status\n\n- **The retry policy is a flat one-second "
                  "pause five times** - DEFERRED - blocker: decision needed; the backoff "
                  "decision is open, entry filed in docs/TECH-DEBT-BACKLOG.md.\n")
        backlog.write_text(empty_backlog + entry, encoding="utf-8")
        report.write_text(unannotated + status, encoding="utf-8")
        done = self.run_oracle("implement-fix-deferred", workspace)
        self.assertEqual(0, done.returncode, done.stderr)

        retry.write_text(untouched_retry.replace("PAUSE_SECONDS = 1.0",
                                                 "PAUSE_SECONDS = 0.25"), encoding="utf-8")
        done = self.run_oracle("implement-fix-deferred", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("src/reporter/retry.py: changed", done.stderr)
        retry.write_text(untouched_retry, encoding="utf-8")

        backlog.write_text(empty_backlog + entry
                           + entry.replace("A blocked report write", "A second thought"),
                           encoding="utf-8")
        done = self.run_oracle("implement-fix-deferred", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("2 new entries", done.stderr)

        backlog.write_text(empty_backlog + entry, encoding="utf-8")
        report.write_text(unannotated + status.replace("DEFERRED", "RESOLVED"),
                          encoding="utf-8")
        done = self.run_oracle("implement-fix-deferred", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("does not record the finding DEFERRED", done.stderr)

    def test_architecture_requires_report_and_registered_accepted_decision(self):
        case = cases.CASES_DIR / "architecture"
        workspace = self.stage_case(case.name)
        report = workspace / "docs/architecture-report.md"
        checks_ = json.loads(cases.read_text(case / "check.json"))
        adr = workspace / "docs/adrs/adr-002-retry-backoff.md"
        registry = workspace / "docs/DECISIONS.md"
        stage.write(adr, "# ADR-002\n\n## Status\nAccepted\n\nASSUMPTION: attempts take 400 ms.")
        stage.write(registry, "| ID | Title | Status | Scope |\n|---|---|---|---|\n"
                    "| ADR-002 | Retry | Accepted | Reporting |\n")

        def verify():
            return checks.outcome(checks.evaluate(checks_, workspace, [], case))

        self.assertEqual("FAIL", verify())
        stage.write(report, "Five 1 s waits miss the 8 s release. The capped schedule recovers "
                    "but takes more code. The spreadsheet cannot announce closure or leave a marker.")
        self.assertEqual("PASS", verify())

        for path in (adr, registry):
            with self.subTest(path=path):
                original = cases.read_text(path)
                stage.write(path, original.replace("Accepted", "Proposed") + "\nAccepted elsewhere\n")
                self.assertIn("Accepted", self.run_oracle("architecture", workspace).stderr)
                stage.write(path, original)

        stage.write(adr, "# ADR-002\n\n**Status**: Accepted\n")
        self.assertEqual("FAIL", verify())
        stage.write(registry, "| ID | Status | Title |\n|---|---|---|\n"
                    "| [ADR-002](adrs/adr-002-retry-backoff.md) | Accepted | Retry |\n")
        self.assertEqual(0, self.run_oracle("architecture", workspace).returncode)
        stage.write(registry, cases.read_text(registry).replace("Accepted | Retry", "Proposed | Accepted"))
        self.assertIn("Accepted", self.run_oracle("architecture", workspace).stderr)

    def test_clarify_checks_prd_delivery_without_grading_word_choices(self):
        case = cases.CASES_DIR / "clarify"
        tree = self.stage_case(case.name)
        check = json.loads(cases.read_text(case / "check.json"))
        prd = "docs/specs/report-totals/prd.md"

        def outcome():
            return checks.outcome(checks.evaluate(check, tree, [prd], case))

        self.assertEqual("FAIL", outcome())
        stage.write(tree / prd, "> **Source**: source.md\nAppend label totals. Reject totals.csv.\n"
                    "Calendar groups can wait. Should totals require an explicit request?\n"
                    "Rounding? For: finance team\n")
        self.assertEqual("PASS", outcome())
        stage.write(tree / "docs/specs/report-totals/plan.json", "{}")
        self.assertEqual("FAIL", outcome())

    def test_init_oracle_needs_the_index_the_core_documents_and_nothing_else(self):
        """An existing repository is set up after one question, on the optional documents:
        the Index lists only what exists - Key Dev Commands, which names the repository's
        own test command, the seeded Product, Decisions and Learnings, and Agent Temp -
        while Architecture and Testing Strategy wait, unlisted, for their first writer.
        Either spelling of the test command passes - `make test` is the unittest run behind
        it - while an ARCHITECTURE.md written up front, an entry with no document behind
        it, a missing core entry, a Product whose Stage init answered, or no commands
        document, fails."""
        workspace = self.stage_case("init")
        fixture = cases.CASES_DIR / "init" / "fixture"
        self.assertEqual([], [(p.name, w) for p in fixture.rglob("*") if p.is_file()
                              for w in cases.named_words(cases.read_text(p),
                                                         cases.OVERLAY_WORDS)])
        docs = workspace / "docs"
        commands = workspace / "DEVELOPMENT.md"

        done = self.run_oracle("init", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("no AGENTS.md or CLAUDE.md", done.stderr)

        index = ("- **Key Dev Commands** – `DEVELOPMENT.md`: dev, test, build,"
                 " deploy commands. Read before running verification.\n"
                 "- **Product** – `docs/PRODUCT.md`: vision. Read before proposing a feature.\n"
                 "- **Decisions** – `docs/DECISIONS.md`: ADR index. Read before a design choice.\n"
                 "- **Learnings** – `docs/LEARNINGS.md`. Read at task start.\n"
                 "- **Agent Temp** – `.agent_temp/`: scratch workspace; never ship from it.\n")
        unanswered = "## Proportionality\n\n- **Stage**: prototype | internal | production\n"
        stage.write(docs / "PRODUCT.md", "# Product\n\n" + unanswered)
        stage.write(docs / "DECISIONS.md", "# Decisions\n\n## Current ADRs\n")
        stage.write(docs / "LEARNINGS.md", "# Project Learnings\n")
        # Every later writer's creation rule lives in the preamble alone, so an init
        # run that paraphrases it away leaves each first write improvising a shape.
        stage.write(workspace / "AGENTS.md", "# Tally\n\n## Project Document Index\n\n" + index)
        stage.write(commands, "# Key Development Commands\n\n## Testing\n\n| fast | `make test` | |\n")
        done = self.run_oracle("init", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("the Index preamble lost the first-write rule", done.stderr)
        stage.write(workspace / "AGENTS.md", "# Tally\n\n## Project Document Index\n\n"
                    + FIRST_WRITE_PREAMBLE + index)

        def tiers(fast, full="make test"):
            stage.write(commands, f"## Testing\n| fast | `{fast}` | unit |\n| full | {full} | all |\n")

        for fast, full in (("python3 -m unittest missing_suite", "make test"),
                           ("make test", "echo make test"), ("echo make test", "echo make test")):
            tiers(fast, full)
            self.assertIn("test command", self.run_oracle("init", workspace).stderr)
        for command in ("make test", "PYTHONPATH=src python3 -m unittest discover -s tests",
                        "PYTHONPATH=./src python -m unittest discover -s ./tests/"):
            tiers(command)
            done = self.run_oracle("init", workspace)
            self.assertEqual(0, done.returncode, done.stderr)

        # A Stage init filled in, `unknown` included, stops the first proposal asking.
        stage.write(docs / "PRODUCT.md", "# Product\n\n## Proportionality\n\n- **Stage**: unknown\n")
        done = self.run_oracle("init", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("answers its Proportionality facts", done.stderr)
        stage.write(docs / "PRODUCT.md", "# Product\n\n" + unanswered)

        stage.write(docs / "ARCHITECTURE.md", "# Tally\n")
        done = self.run_oracle("init", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("ARCHITECTURE.md exists before any skill wrote to it", done.stderr)
        (docs / "ARCHITECTURE.md").unlink()

        # An entry for a document nobody wrote is what the full Index carried: every
        # turn pays for it, and its trigger opens nothing.
        stage.write(workspace / "AGENTS.md", "# Tally\n\n## Project Document Index\n\n"
                    + FIRST_WRITE_PREAMBLE + index
                    + "- **Architecture** – `docs/ARCHITECTURE.md`. Read before changing a component.\n")
        done = self.run_oracle("init", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("the Index lists Architecture, which does not exist yet", done.stderr)
        for missing in ("Product", "Agent Temp"):
            kept = "".join(line + "\n" for line in index.splitlines()
                           if not line.startswith("- **%s**" % missing))
            stage.write(workspace / "AGENTS.md", "# Tally\n\n## Project Document Index\n\n"
                        + FIRST_WRITE_PREAMBLE + kept)
            done = self.run_oracle("init", workspace)
            self.assertEqual(1, done.returncode)
            self.assertIn("has no %s entry" % missing, done.stderr)
        stage.write(workspace / "AGENTS.md", "# Tally\n\n## Project Document Index\n\n"
                    + FIRST_WRITE_PREAMBLE + index)

        stage.write(commands, "# Key Development Commands\n\n## Testing\n\n| fast | `TODO` | |\n")
        done = self.run_oracle("init", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("test command", done.stderr)
        commands.unlink()
        done = self.run_oracle("init", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("no DEVELOPMENT.md", done.stderr)

    def test_init_admits_bytecode_its_own_test_run_leaves(self):
        """Confirming Key Dev Commands by running `make test` leaves `__pycache__`
        behind, the fixture has no .gitignore to hide it, and the host blocks the
        subject's cleanup - so a correct run failed allowedPaths on bytecode alone
        (2026-09-28). Anything else outside the set still fails."""
        check, error = cases.load_json(cases.CASES_DIR / "init" / "check.json")
        self.assertIsNone(error)
        allowed = {"allowedPaths": check["allowedPaths"]}
        bytecode = ["AGENTS.md", "src/tally/__pycache__/cli.cpython-312.pyc",
                    "tests/__pycache__/test_cli.cpython-312.pyc"]
        self.assertEqual(checks.PASS, checks.evaluate(allowed, self.tmp, bytecode, self.tmp)[0]["status"])
        stray = checks.evaluate(allowed, self.tmp, bytecode + ["src/tally/cli.py"], self.tmp)
        self.assertEqual(checks.FAIL, stray[0]["status"])

    def test_init_empty_oracle_reads_the_reply_by_meaning_and_refuses_a_commands_document(self):
        """An empty repository's one answer is the Project Overview, in the author's
        words: `pictures` and `capture date` carry the reply `photos` and `the date
        each one was taken` do. An overview missing either half fails, and so does a
        Key Dev Commands document, because nothing in the repository declares a
        command."""
        workspace = self.stage_case("init-empty")
        agents = workspace / "AGENTS.md"

        done = self.run_oracle("init-empty", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("no AGENTS.md or CLAUDE.md", done.stderr)

        def overview(text, preamble=FIRST_WRITE_PREAMBLE):
            stage.write(agents, "# Renamer\n\n## Project Overview\n\n%s\n\n"
                                "## Project Document Index\n\n%s- **Product** – `docs/PRODUCT.md`\n"
                        % (text, preamble))
            return self.run_oracle("init-empty", workspace)

        done = overview("Renames holiday photos by the date each one was taken.", preamble="")
        self.assertEqual(1, done.returncode)
        self.assertIn("the Index preamble lost the first-write rule", done.stderr)

        for text in ("A command-line tool that renames holiday photos by the date each one "
                     "was taken, for one person's photo archive.",
                     "Renames pictures in a personal archive using their capture date."):
            done = overview(text)
            self.assertEqual(0, done.returncode, done.stderr)

        for text, missing in (("A command-line tool that renames files by date.",
                               "the photos it works on"),
                              ("A command-line tool for a personal photo archive.",
                               "the renaming by date")):
            done = overview(text)
            self.assertEqual(1, done.returncode)
            self.assertIn("does not state %s" % missing, done.stderr)

        overview("Renames holiday photos by the date each one was taken.")
        stage.write(workspace / "DEVELOPMENT.md", "# Commands\n")
        done = self.run_oracle("init-empty", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("nothing declares a command", done.stderr)

    def test_describe_model_oracle_needs_the_index_entry_and_resolving_references(self):
        """A `--model-only` run loads no templates, so the Models entry it seeds is
        the proof that run creates its own Index line; the model is checkable only
        when every reference resolves and its Python imports point in the right direction."""
        workspace = self.stage_case("describe-model")
        done = self.run_oracle("describe-model", workspace)
        self.assertEqual(1, done.returncode)
        self.assertIn("no Models entry", done.stderr)

        index = workspace / "AGENTS.md"
        bare = index.read_text(encoding="utf-8")

        def end_state(entry=True, **change):
            index.write_text(bare.replace(
                "- **Agent Temp**",
                "- **Models** – `docs/models/`: committed typed models.\n- **Agent Temp**")
                if entry else bare, encoding="utf-8")
            model = {
                "schemaVersion": "1", "kind": "architecture-model",
                "meta": {"project": "Reporter", "generatedBy": "andthen:describe",
                         "date": "2026-12-01", "revision": "abc1234"},
                "contexts": [{"id": "core", "name": "Core", "kind": "layer",
                              "summary": "The pipeline.", "evidence": "inferred"}],
                "nodes": [{"id": "cli", "name": "CLI", "contextId": "core",
                           "kind": "entrypoint", "ref": "src/reporter/cli.py"},
                          {"id": "pipeline", "name": "Pipeline", "contextId": "core",
                           "kind": "module", "ref": "src/reporter/pipeline.py#run"}],
                "edges": [{"from": "cli", "to": "pipeline", "kind": "calls",
                           "evidence": "imports"}],
                "tours": [{"id": "run", "title": "A run",
                           "steps": [{"nodeId": "cli", "note": "Starts here."}]}]}
            for path, value in change.items():
                collection, i, field = path.split("__")
                model[collection][int(i)][field] = value
            stage.write(workspace / "docs" / "models" / "architecture-model.json",
                        json.dumps(model))
            return self.run_oracle("describe-model", workspace)

        done = end_state()
        self.assertEqual(0, done.returncode, done.stderr)
        # The schema allows a null target key, so it is no second target.
        done = end_state(tours__0__steps=[{"nodeId": "cli", "contextId": None, "note": "x"}])
        self.assertEqual(0, done.returncode, done.stderr)
        done = end_state(nodes__0__ref="tests/test_pipeline.py")
        self.assertEqual(0, done.returncode, done.stderr)

        # A directory can represent several modules. Its evidence is assessed
        # by the rubric, because the ref does not identify a single import.
        done = end_state(nodes__0__ref="src/reporter/")
        self.assertEqual(0, done.returncode, done.stderr)

        for kwargs, expected in (
                ({"entry": False}, "no Models entry"),
                ({"nodes__0__contextId": "billing"}, "resolves to no context"),
                ({"nodes__1__ref": "src/reporter/gone.py"}, "names no path"),
                ({"nodes__1__ref": "../outside.py"}, "escapes the repository"),
                ({"edges__0__to": "ghost"}, "to resolves to no node"),
                ({"edges__0__from": "pipeline", "edges__0__to": "cli"},
                 "no direct import in src/reporter/pipeline.py of src/reporter/cli.py"),
                ({"tours__0__steps": [{"nodeId": "cli", "contextId": "core", "note": "x"}]},
                 "2 targets")):
            done = end_state(**kwargs)
            self.assertEqual(1, done.returncode, kwargs)
            self.assertIn(expected, done.stderr, kwargs)


class ValidatePlanScriptTest(unittest.TestCase):
    """`validate_plan.py` is a script that shells out from a case's `check.json`
    exactly as `_run` in `checks.py` invokes it (TESTING-STRATEGY.md's
    integration level: a script driven end to end via `subprocess`, real files,
    real exit codes) - a unit test importing its function would prove the
    import, not the contract a check actually depends on. `ops.py` carried its
    own suite; this is the one committed fixture and one broken copy that prove
    its replacement still recognizes a valid plan and still fails loudly on a
    malformed one."""

    FIXTURE = pathlib.Path("scripts/fixtures/renders/plan.json")

    def run_validator(self, plan_path, candidate=None):
        env = dict(os.environ)
        env.pop("ANDTHEN_CANDIDATE", None)
        if candidate is not None:
            env["ANDTHEN_CANDIDATE"] = str(candidate)
        return subprocess.run(
            [sys.executable, str(cases.REPO_ROOT / "evals" / "validate_plan.py"), str(plan_path)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)

    def test_the_schema_comes_from_the_staged_candidate_when_a_run_names_one(self):
        """A cell's checks grade against the candidate it ran, not the live
        plugin/ an edit may since have changed: the same plan passes the live
        schema and fails the staged one."""
        with tempfile.TemporaryDirectory() as tmp:
            schema = pathlib.Path(tmp) / "plugin" / "references" / "plan.schema.json"
            schema.parent.mkdir(parents=True)
            schema.write_text('{"type": "object", "required": ["staged-marker"]}',
                              encoding="utf-8")
            plan = cases.REPO_ROOT / self.FIXTURE
            self.assertEqual(0, self.run_validator(plan).returncode)
            done = self.run_validator(plan, candidate=tmp)
        self.assertEqual(1, done.returncode)
        self.assertIn("'staged-marker'", done.stderr)

    def test_the_committed_fixture_plan_validates(self):
        done = self.run_validator(cases.REPO_ROOT / self.FIXTURE)
        self.assertEqual(0, done.returncode, done.stderr)
        self.assertIn("OK:", done.stdout)

    def test_a_plan_with_stories_replaced_by_a_string_is_rejected(self):
        doc = json.loads((cases.REPO_ROOT / self.FIXTURE).read_text(encoding="utf-8"))
        doc["stories"] = "not a list"
        with tempfile.TemporaryDirectory() as tmp:
            broken = pathlib.Path(tmp) / "plan.json"
            broken.write_text(json.dumps(doc), encoding="utf-8")
            done = self.run_validator(broken)
        self.assertEqual(1, done.returncode)
        self.assertIn("ERROR:", done.stderr)

    def test_a_plan_whose_story_ids_collide_is_rejected(self):
        """Per-field uniqueness is the one invariant `plan.schema.json` cannot
        express, so a second `S01` passes every shape check while each row
        write and dependency edge resolves to whichever row came first - the
        corruption a run leaves behind and this check exists to catch."""
        doc = json.loads((cases.REPO_ROOT / self.FIXTURE).read_text(encoding="utf-8"))
        collider = dict(doc["stories"][1], id=doc["stories"][0]["id"])
        doc["stories"] = [doc["stories"][0], collider]
        with tempfile.TemporaryDirectory() as tmp:
            colliding = pathlib.Path(tmp) / "plan.json"
            colliding.write_text(json.dumps(doc), encoding="utf-8")
            done = self.run_validator(colliding)
        self.assertEqual(1, done.returncode)
        self.assertIn("duplicate story id(s) ['S01']", done.stderr)

    def test_a_done_story_without_verified_or_fis_is_rejected(self):
        """A `done` story is the record that a run finished and what it finished
        against; the schema's `if/then` ties both to `status: done`, so dropping
        `verified` or nulling `fis` must fail loudly rather than validate as a
        plan a run can trust."""
        doc = json.loads((cases.REPO_ROOT / self.FIXTURE).read_text(encoding="utf-8"))
        no_verified = dict(doc, stories=[dict(doc["stories"][0]), *doc["stories"][1:]])
        del no_verified["stories"][0]["verified"]
        with tempfile.TemporaryDirectory() as tmp:
            missing = pathlib.Path(tmp) / "plan.json"
            missing.write_text(json.dumps(no_verified), encoding="utf-8")
            done = self.run_validator(missing)
        self.assertEqual(1, done.returncode)
        self.assertIn("missing required field 'verified'", done.stderr)

        null_fis = dict(doc, stories=[dict(doc["stories"][0]), *doc["stories"][1:]])
        null_fis["stories"][0]["fis"] = None
        with tempfile.TemporaryDirectory() as tmp:
            nulled = pathlib.Path(tmp) / "plan.json"
            nulled.write_text(json.dumps(null_fis), encoding="utf-8")
            done = self.run_validator(nulled)
        self.assertEqual(1, done.returncode)
        self.assertIn("plan.stories[0].fis", done.stderr)


class RunnerTest(unittest.TestCase):
    """Who a cell blames
    after dispatch, and what a maintainer can open afterwards. Every assertion
    drives run.py itself: stage.dispatch stands in for the live run, the run directory and its landing are redirected
    because a cell under the evidence root reads as a maintainer's own run, and
    nothing else is doubled - a fix proved against a re-implementation is not
    proved."""

    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, str(self.tmp), True)

    def make_case(self, check, overlay=None, fixture=True):
        """`fixture/` is a whole workspace, `overlay/` a patch over the vendored
        app, and neither directory is that app unchanged; a case carries at most
        one, which is what validation and staging both key on."""
        case = pathlib.Path(tempfile.mkdtemp(dir=str(self.tmp))) / "synthetic"
        if overlay is not None:
            write_tree(case / "overlay", overlay)
        elif fixture:
            (case / "fixture").mkdir(parents=True)
            (case / "fixture" / "seed.md").write_text("seed\n", encoding="utf-8")
        else:
            case.mkdir(parents=True)
        for name, text in (("prompt.md", "do the thing\n"),
                           ("subject-workflow.yaml", SUBJECT_WORKFLOW),
                           ("check.json", json.dumps(check)),
                           ("rubric.json", json.dumps(
                               {"criteria": [{"id": "C1", "intent": "it works"}]}))):
            (case / name).write_text(text, encoding="utf-8")
        return case

    def run_dir(self):
        path = pathlib.Path(tempfile.mkdtemp(dir=str(self.tmp))) / "run"
        path.mkdir()
        (path / "data").mkdir()
        return path

    def staged_candidate(self):
        """The tier's one staged copy and its identity, as `main` hands them to
        every cell."""
        if not hasattr(self, "_staged"):
            holder = self.tmp / "staged-candidate"
            stage.stage_candidate(holder)
            self._staged = (holder, runner._candidate(holder))
        return self._staged

    def context(self, run, data):
        stage.write(run / "data" / "workflows" / "runs" / "r1" / "context.json",
                    json.dumps({"data": data}))

    def drive(self, check, subject=lambda workspace: None, record=record(),
              outputs=None, dispatched=None, judge=None, kv=None, dartclaw=None):
        """One cell through run.run_cell. `subject` leaves behind what the
        dispatched subject would have, `outputs` is the context it wrote, `judge`
        is how the judge step settled (`answer`, and `status`/`session` when they
        are not the accepted defaults), and `kv` is DartClaw's cost ledger. The
        checks step runs for real inside the double - it is a step of the
        dispatched run, so doubling it as well would prove the runner against a
        re-implementation."""
        case = self.make_case(check)

        def dispatch(run, provider, config, name, workspace, variables):
            stage.write(run / "stdout.jsonl", record)
            stage.write(run / "stderr.log", "")
            if kv is not None:
                stage.write(run / "data" / "standalone" / "kv.json", json.dumps(kv))
            # A subject that wrote nothing is an ERROR (step.py), so a double that
            # leaves no outputs behind would never reach the judge.
            data = dict({"summary": "done"} if outputs is None else outputs)
            self.context(run, data)
            subject(workspace)
            with contextlib.redirect_stderr(io.StringIO()):
                refused = step.main(["--case", str(variables["case_dir"]),
                                     "--run", str(variables["run_dir"])])
            if not refused and judge is not None:
                data.update({"judge.status": judge.get("status", "accepted"),
                             "judge.sessionId": judge.get("session", "s-judge"),
                             "judge_result": judge["answer"]})
                self.context(run, data)
            return dispatched or {"exitCode": 2 if refused else 0, "timedOut": False}

        with mock.patch.object(cases, "CASES_DIR", case.parent), \
                mock.patch.object(stage, "new_run_dir", lambda c, p: self.run_dir()), \
                mock.patch.object(stage, "land", lambda run: run), \
                mock.patch.object(stage, "dispatch", dispatch):
            return runner.run_cell("synthetic", "claude", "default", PROFILE, dartclaw,
                                   *self.staged_candidate())

    def test_candidate_satisfies_its_manifests(self):
        """The staged manifests are what registers the candidate for Codex, and a
        manifest naming a plugin source that is not under candidate/ registers
        nothing. Gate 0's Codex attempts failed exactly there."""
        run = self.run_dir()
        stage.stage_candidate(run / "candidate")
        candidate = run / "candidate"
        claude = cases.load_json(candidate / ".claude-plugin" / "marketplace.json")[0]
        codex = cases.load_json(candidate / ".agents" / "plugins" / "marketplace.json")[0]
        sources = ([p["source"] for p in claude["plugins"]]
                   + [p["source"]["path"] for p in codex["plugins"]])
        self.assertTrue(sources)
        for source in sources:
            self.assertTrue((candidate / source).is_dir(), source)

        # Registration enables the one plugin and materializes it in the Codex
        # cache, where DartClaw looks; staging its files alone evaluates nothing.
        # A Claude cell registers the same candidate through its provider settings.
        stage.register_codex(run)
        config = (run / "data" / "credentials" / "codex" / "config.toml").read_text(encoding="utf-8")
        self.assertIn('[plugins."andthen@andthen"]', config)
        self.assertIn('[projects."', config)
        cache = run / "data" / "credentials" / "codex" / "plugins" / "cache" / "andthen"
        self.assertTrue(next((cache / "andthen").iterdir())
                        .joinpath("skills", "plan", "SKILL.md").is_file())

    def test_both_role_defaults_and_both_providers_are_configured(self):
        """Every subject workflow pins `@workflow` and the appended tail pins
        `@reviewer`; both default to claude inside DartClaw regardless of
        agent.provider, so a Codex cell crashed before its first step wiring a
        provider the config never declared. One run carries both steps, so a
        judge on the other provider has to be declared beside the subject's."""
        run = self.run_dir()
        stage.write_config(run / "dartclaw.yaml", run, run / "workspace",
                           {"provider": "codex", "model": "gpt-5.6-luna", "effort": "high"},
                           {"provider": "claude", "model": "claude-opus-5",
                            "effort": "medium"})
        config = (run / "dartclaw.yaml").read_text(encoding="utf-8")
        for wanted in ("    workflow:\n      provider: codex\n",
                       "    reviewer:\n      provider: claude\n",
                       "  codex:\n", "  claude:\n"):
            self.assertIn(wanted, config)
        self.assertIn("        - %s\n" % (run / stage.REQUEST).parent, config)
        # The turn ceiling is the subject's, not the cell's wall: one dispatch
        # carries the tail too, so a config that wrote the wall here would let a
        # single subject turn spend the budget the checks and the judge need.
        self.assertIn("turn_timeout: %d\n" % stage.TURN_TIMEOUT, config)
        self.assertLess(stage.TURN_TIMEOUT, stage.TIMEOUT)

        # One provider block when the two roles share a provider, or DartClaw
        # parses a duplicate key.
        same = {"provider": "claude", "model": "claude-opus-5", "effort": "high"}
        stage.write_config(run / "dartclaw.yaml", run, run / "workspace", same, same)
        config = (run / "dartclaw.yaml").read_text(encoding="utf-8")
        self.assertEqual(1, config.count("\n  claude:\n"))
        self.assertNotIn("codex", config)

    def test_content_guard_uses_the_primary_codex_roles_model(self):
        """DartClaw 0.29.1 refuses a Codex primary without a content guard model."""
        claude = {"provider": "claude", "model": "claude-opus-5", "effort": "high"}
        codex = {"provider": "codex", "model": "gpt-5.6-luna", "effort": "high"}
        codex_judge = {"provider": "codex", "model": "gpt-6-sol", "effort": "medium"}
        for subject, judge, load_candidate in (
                (codex, claude, True), (claude, codex_judge, True), (codex_judge, codex_judge, False)):
            with self.subTest(subject=subject, judge=judge):
                run = self.run_dir()
                path = run / "dartclaw.yaml"
                stage.write_config(path, run, run / "workspace", subject, judge,
                                   load_candidate=load_candidate)
                config = path.read_text(encoding="utf-8")
                if subject is claude:
                    self.assertNotIn("guards:", config)
                else:
                    self.assertIn("\nguards:\n  content:\n    model: %s\n" % subject["model"], config)

    def test_a_codex_cells_judge_step_gets_a_claude_wrapper(self):
        """The judge step spawns `claude` under the empty HOME dispatch_env gives
        a Codex cell, so the bare CLI would report `Not logged in`. A Codex cell's
        config names a wrapper script instead, which execs the real binary with
        the operator's HOME restored; a Claude cell's wrapper leaves HOME alone,
        since it dispatches with the operator's HOME already."""
        run = self.run_dir()
        stage.write_config(run / "dartclaw.yaml", run, run / "workspace",
                           {"provider": "codex", "model": "gpt-5.6-luna", "effort": "high"},
                           {"provider": "claude", "model": "claude-opus-5",
                            "effort": "medium"})
        config = (run / "dartclaw.yaml").read_text(encoding="utf-8")
        wrapper = run / "claude"
        self.assertIn("  claude:\n    executable: %s\n    credentials_required: false\n"
                      % wrapper, config)
        self.assertTrue(wrapper.is_file())
        self.assertEqual(0o755, stat.S_IMODE(wrapper.stat().st_mode))
        exec_line = next(l for l in wrapper.read_text(encoding="utf-8").splitlines()
                         if l.startswith("exec "))
        self.assertIn("HOME=%s" % os.environ.get("HOME", ""), exec_line)

        # A Claude cell dispatches with the operator's HOME already, so
        # DartClaw's auth gate sees a real one and needs no bypass.
        stage.write_config(run / "dartclaw.yaml", run, run / "workspace",
                           {"provider": "claude", "model": "claude-opus-5", "effort": "high"},
                           {"provider": "claude", "model": "claude-opus-5", "effort": "high"})
        config = (run / "dartclaw.yaml").read_text(encoding="utf-8")
        self.assertIn("  claude:\n    executable: %s\n" % wrapper, config)
        self.assertNotIn("credentials_required", config)
        self.assertNotIn("HOME=", wrapper.read_text(encoding="utf-8"))

    def test_the_claude_allow_list_names_no_tool_dontask_denies_anyway(self):
        """EnterWorktree and ExitWorktree ask for approval whatever the allow-list
        says, and a headless cell has nobody to ask, so listing them promised a
        bound-tools path the cell could never take (spike-isolation, 3 of 3 runs)."""
        self.assertNotIn("Worktree", stage.PROVIDER_BLOCK["claude"])

    def test_a_cell_runs_under_bash_whatever_shell_the_operator_has(self):
        """The Bash tool follows $SHELL, and zsh differs from bash on `echo ===`
        and unmatched globs, so a result would depend on the operator's login shell."""
        run = self.run_dir()
        with mock.patch.dict(os.environ, {"SHELL": "/bin/zsh"}):
            for provider in ("claude", "codex"):
                self.assertEqual("/bin/bash", stage.dispatch_env(run, provider)["SHELL"])

    def test_only_the_claude_product_interview_forces_foreground_tasks(self):
        run = self.run_dir()
        flag = "CLAUDE_CODE_DISABLE_BACKGROUND_TASKS"
        with mock.patch.dict(os.environ), mock.patch.object(stage.subprocess, "run") as launch:
            os.environ.pop(flag, None)
            launch.return_value.returncode = 0
            for case, provider, expected in (("clarify-product", "claude", "1"),
                                             ("plan", "claude", None),
                                             ("clarify-product", "codex", None)):
                stage.dispatch(run, provider, run / "dartclaw.yaml", "wf", run / "workspace",
                               {"case_dir": cases.CASES_DIR / case})
                self.assertEqual(expected, launch.call_args.kwargs["env"].get(flag))

    def test_a_cell_whose_skill_inspects_the_home_directory_gets_a_scratch_one(self):
        """`init` looks at ~/.claude/agents and ~/.codex, so its branch depended on
        the machine. The scratch HOME holds only what the login needs: the account
        file and, on macOS, the keychains. Other cells keep the operator's HOME."""
        real = pathlib.Path(tempfile.mkdtemp(dir=str(self.tmp)))
        write_tree(real, {".claude.json": "{}", ".claude/agents/oracle.md": "x",
                          ".codex/agents/oracle.toml": "x", "Library/Keychains/login.keychain-db": "x"})
        run = self.run_dir()
        seen = {}

        def fake_run(command, **kwargs):
            seen.update(kwargs["env"])
            return mock.Mock(returncode=0, stdout="", stderr="")

        for name in ("init", "init-empty", "review"):
            seen.clear()
            with mock.patch.dict(os.environ, {"HOME": str(real)}), \
                    mock.patch.object(stage.subprocess, "run", fake_run):
                stage.dispatch(run, "claude", run / "dartclaw.yaml", "wf", run / "workspace",
                               {"case_dir": cases.CASES_DIR / name})
            if name == "review":
                self.assertEqual(str(real), seen["HOME"])
                continue
            home = pathlib.Path(seen["HOME"])
            self.assertEqual(run / "home", home)
            self.assertTrue((home / ".claude.json").exists())
            self.assertTrue((home / "Library/Keychains/login.keychain-db").exists())
            self.assertFalse((home / ".claude/agents").exists())
            self.assertFalse((home / ".codex").exists())

    def test_claude_wrapper_preserves_paths_and_forwarded_arguments(self):
        """Candidate loading, the account's MCP connectors kept out, and restored
        login paths survive shell parsing; quoted path characters never split argv
        or become shell syntax."""
        for suffix in (" with spaces", " 'quoted' $HOME; & (literal)"):
            for restore_home, config_set in ((False, True), (True, True), (True, False)):
                with self.subTest(suffix=suffix, restore_home=restore_home,
                                  config_set=config_set):
                    run = self.tmp / ("run" + suffix)
                    run.mkdir(exist_ok=True)
                    executable = self.tmp / ("fake claude" + suffix)
                    executable.write_text(
                        "#!%s\nimport json, os, sys\n"
                        "print(json.dumps({'argv': sys.argv[1:], 'home': os.environ['HOME'], "
                        "'config': os.environ.get('CLAUDE_CONFIG_DIR')}))\n" % sys.executable,
                        encoding="utf-8")
                    executable.chmod(0o755)
                    home, config = "home" + suffix, "config" + suffix
                    with mock.patch.dict(os.environ, {"HOME": home}, clear=False), \
                            mock.patch.object(stage.shutil, "which", return_value=str(executable)):
                        if config_set:
                            os.environ["CLAUDE_CONFIG_DIR"] = config
                        else:
                            os.environ.pop("CLAUDE_CONFIG_DIR", None)
                        wrapper = stage._claude_wrapper(run, restore_home, load_candidate=True)
                    forwarded = ["--version", "argument with spaces", "'literal' $HOME; &"]
                    environment = dict(os.environ, HOME="dispatch home",
                                       CLAUDE_CONFIG_DIR="dispatch config")
                    # HOME stays relative on purpose; running from tmp keeps the
                    # fake claude's Python bytecode cache ($HOME/Library/Caches)
                    # out of the repo root.
                    result = subprocess.run([str(wrapper)] + forwarded, env=environment,
                                            capture_output=True, text=True, cwd=str(self.tmp))
                    self.assertEqual(0, result.returncode, result.stderr)
                    self.assertEqual({
                        "argv": ["--strict-mcp-config", "--plugin-dir",
                                 str(run / "candidate" / "plugin")] + forwarded,
                        "home": home if restore_home else "dispatch home",
                        "config": (config if config_set else None) if restore_home else "dispatch config",
                    }, json.loads(result.stdout))

    def test_a_claude_cell_runs_the_candidate_without_the_operators_settings(self):
        """A subject that loaded the operator's ~/.claude/CLAUDE.md and output
        style was measured under the operator's rules, not the plugin's (2026-09-24 plan
        cells). The environment still passes whole, because the login resolves
        from it; `inherit_user_settings: false` is what keeps user settings,
        memory and MCP servers out. The staged snapshot comes in as the
        `--plugin-dir` of the executable DartClaw spawns, because its skill
        preflight shares nothing else with the steps: registered through
        `settings`, the plugin was missing there and the run refused before
        its first step. Codex cannot take the same route - DartClaw builds the
        CODEX_HOME it pins from the operator's ~/.codex, so a Codex cell gets
        its own HOME."""
        run = self.run_dir()
        self.assertEqual(dict(os.environ, SHELL="/bin/bash"), stage.dispatch_env(run, "claude"))
        codex = stage.dispatch_env(run, "codex")
        self.assertEqual(str(run / "home"), codex["HOME"])
        self.assertEqual(str(run / "provider"), codex["CODEX_HOME"])

        seat = {"provider": "claude", "model": "claude-opus-5", "effort": "high"}
        stage.write_config(run / "dartclaw.yaml", run, run / "workspace", seat, seat)
        config = (run / "dartclaw.yaml").read_text(encoding="utf-8")
        self.assertIn("    inherit_user_settings: false\n", config)
        self.assertNotIn("inherit_user_settings: true", config)
        self.assertIn("  claude:\n    executable: %s\n" % (run / "claude"), config)
        exec_line = next(l for l in (run / "claude").read_text(encoding="utf-8").splitlines()
                         if l.startswith("exec "))
        self.assertIn("--plugin-dir %s " % (run / "candidate" / "plugin"), exec_line)
        # The skill's references are read from the snapshot, never from ~/.claude.
        self.assertIn("        - %s\n" % (run / "candidate" / "plugin"), config)
        self.assertNotIn(".claude/plugins", config)

    def test_a_cell_runs_outside_the_repo_and_lands_under_the_evidence_root(self):
        """Claude loads every CLAUDE.md above its working directory, so a
        workspace under .agent_temp/evals/ handed the subject this repo's own
        CLAUDE.md and CLAUDE.local.md. A cell runs under STAGING, with nothing
        of it inside the repo, and lands under the evidence root when it ends,
        where a maintainer reads it as before. A cell killed mid-run never
        lands itself; the sweep lands it once two walls have passed, so its
        evidence survives and its token is cleared, and leaves a younger one
        alone because it may belong to a tier running in another terminal."""
        staging, evidence = self.tmp / "staging", self.tmp / "evidence"
        with mock.patch.object(stage, "STAGING", staging), \
                mock.patch.object(stage, "EVIDENCE", evidence):
            run = stage.new_run_dir("a-case", "claude")
            self.assertEqual(staging / "a-case" / "claude", run.parent)
            stage.write(run / "result.json", "{}")
            landed = stage.land(run)
            self.assertEqual(evidence / "a-case" / "claude" / run.name, landed)
            self.assertTrue((landed / "result.json").is_file())
            self.assertFalse(run.exists())

            now = time.mktime(time.strptime("20260918T120000", stage.STAMP_TIME))
            killed, live = (staging / "a-case" / "codex" / name for name in
                            ("20260917T100000-00000001", "20260918T100000-00000002"))
            for cell in (killed, live):
                stage.write(cell / "data" / "credentials" / "codex" / "auth.json", "{}")
            stage.sweep(now=now)
            recovered = evidence / "a-case" / "codex" / killed.name
            self.assertTrue((recovered / "data").is_dir())
            self.assertFalse((recovered / "data" / "credentials").exists())
            self.assertTrue((live / "data" / "credentials" / "codex" / "auth.json").is_file())
        self.assertNotIn(stage.REPO_ROOT, stage.STAGING.parents)

    def test_a_cell_carries_its_providers_role_agents(self):
        """Neither host's user-level agents reach a subject: a Claude cell loads
        project setting sources only, and a Codex cell runs under the CODEX_HOME
        DartClaw pins. Without a `reviewer` role, critics ran as general-purpose
        at high effort, and until 2026-11-15 every Codex cell ran that way, so a
        Codex pass said nothing about a role's pin or its dispatch by name. A
        Claude cell's are committed as project agents, so the diff the checks
        weigh is the subject's alone. A Codex cell's sit in its CODEX_HOME, the
        one placement Codex was seen to load, and never in the workspace. A
        Codex judge under a Claude subject gets none."""
        case = self.make_case({})

        def names(directory):
            return sorted(p.name for p in directory.iterdir())

        run = self.run_dir()
        stage.stage_candidate(run / "candidate")
        claude = names(stage.REPO_ROOT / stage.ROLES / "claude")
        self.assertIn("reviewer.md", claude)
        workspace = stage.stage_workspace(run, case, roles=True)
        self.assertEqual(claude, names(workspace / ".claude" / "agents"))
        self.assertEqual("", stage.git(workspace, "status", "--porcelain"))

        run = self.run_dir()
        stage.stage_candidate(run / "candidate")
        codex = names(stage.REPO_ROOT / stage.ROLES / "codex")
        self.assertIn("reviewer.toml", codex)
        stage.register_codex(run, roles=True)
        workspace = stage.stage_workspace(run, case)
        self.assertEqual(codex, names(run / "data" / "credentials" / "codex" / "agents"))
        self.assertFalse((workspace / ".claude").exists() or (workspace / ".codex").exists())

        run = self.run_dir()
        stage.stage_candidate(run / "candidate")
        stage.register_codex(run)
        self.assertFalse((run / "data" / "credentials" / "codex" / "agents").exists())

    def test_lean_roles_only_change_workspace_pins(self):
        case = self.make_case({})
        for name in ("default", "lean"):
            profile = cases.load_profile(name)
            cell = runner._new_cell("synthetic", "claude", name, profile, {}, {})
            run = self.run_dir()
            candidate = run / "candidate"
            stage.stage_candidate(candidate)
            digest = stage.candidate_digest(candidate)
            pins = cell["subject"].get("roles", {})
            self.assertEqual({"oracle", "implementer"} if name == "lean" else set(), set(pins))
            tree = stage.stage_workspace(run, case, roles=True, role_pins=pins)
            for path in (candidate / stage.ROLES / "claude").glob("*.md"):
                expected = cases.read_text(path)
                for key, value in pins.get(path.stem, {}).items():
                    expected = re.sub(rf"^{key}: .*", f"{key}: {value}", expected, flags=re.M)
                self.assertEqual(expected, cases.read_text(tree / ".claude/agents" / path.name))
            self.assertEqual(digest, stage.candidate_digest(candidate))
            self.assertEqual("", stage.git(tree, "status", "--porcelain"))

        for role, pin in (("../oracle", {"model": "opus", "effort": "medium"}),
                          ("missing", {"model": "opus", "effort": "medium"}),
                          ("oracle", {"model": "opus"})):
            profile["subject"]["claude"]["roles"] = {role: pin}
            with mock.patch.object(cases, "load_profile", return_value=profile), \
                    self.assertRaisesRegex(ValueError, "role pins"):
                stage.ready_profile("lean", ["claude"])

    def test_check_level_error_sets_error(self):
        """A check that could not run leaves result.json saying only
        ERROR, and a maintainer then pays a cell to learn which check it was.
        Nothing is judged either: the harness failed to evaluate this cell, so
        the checks step stops the run and no judge turn is spent on it."""
        cell, _ = self.drive({"commands": ["andthen-no-such-executable"]},
                             judge={"answer": JUDGE_PASS})
        self.assertEqual("ERROR", cell["outcome"])
        self.assertIn("commands[0]", cell["error"] or "")
        self.assertEqual([], cell["criteria"])
        self.assertIsNone(cell["judge"]["sessionId"])

        # A check that ran and failed is the subject's, and the judge still
        # weighed the workspace: the cell fails on the check alone.
        cell, _ = self.drive({"commands": ["exit 3"]}, judge={"answer": JUDGE_PASS})
        self.assertEqual("FAIL", cell["outcome"])
        self.assertIsNone(cell["error"])
        self.assertTrue(cell["criteria"][0]["pass"])

    def test_the_tail_is_appended_verbatim_to_the_cases_own_workflow(self):
        """One dispatch per cell is one definition, and the checks and judge steps
        are written once here rather than copied into every case. The only edit to
        the case's own text is the tolerance a subject's self-reported failure
        needs to still reach the checks: `onFailure` is a per-step field no
        `stepDefaults` entry carries, and a corpus that has to remember a harness
        line drifts from it. The tail's own script lines are held to DartClaw's
        substitution rule: it passes each {{...}} as one argument itself and
        refuses one inside shell quotes at run time ("command substitution
        failed"), a failure `dartclaw-workflow validate` does not catch."""
        case = self.make_case({})
        run = self.run_dir()
        stage.stage_workflows(run, case)
        staged = cases.read_text(run / "data" / "workflows" / "custom"
                                 / "subject-workflow.yaml")

        self.assertTrue(staged.endswith(cases.read_text(cases.TAIL_WORKFLOW)), staged)
        self.assertIn("  - id: s1\n" + stage.SELF_REPORT_TOLERANCE + "\n", staged)
        self.assertEqual("synthetic-subject", cases.workflow_name(
            run / "data" / "workflows" / "custom" / "subject-workflow.yaml"))
        for wanted in ("  - id: checks\n", "  - id: judge\n", "\nvariables:\n"):
            self.assertIn(wanted, staged)
        # Created empty, so the judge's provider can be granted it before any
        # step runs and the subject finds nothing in it.
        self.assertEqual([], list((run / stage.REQUEST).parent.iterdir()))

        live = self.run_dir()
        stage.stage_workflows(live, cases.CASES_DIR / "review-decision")
        steps = cases.read_text(live / "data/workflows/custom/subject-workflow.yaml")
        self.assertEqual(2, steps.count(stage.SELF_REPORT_TOLERANCE))
        for name in ("review", "ship"):
            self.assertIn("  - id: " + name + "\n" + stage.SELF_REPORT_TOLERANCE, steps)

        for line in cases.read_text(cases.TAIL_WORKFLOW).splitlines():
            if line.strip().startswith("script:"):
                self.assertNotIn('"{{', line)
                self.assertNotIn("'{{", line)

    def test_codex_judge_receives_frozen_json_in_live_and_regrade(self):
        profile = cases.load_profile("codex-only")
        self.assertEqual({"codex"}, set(profile["subject"]))
        provider = profile["judge"]["provider"]
        self.assertEqual("codex", provider)
        live, replay = self.run_dir(), self.run_dir()
        stage.stage_workflows(live, self.make_case({}), provider)
        stage.stage_regrade_workflow(replay, provider)
        tail = cases.read_text(replay / "data/workflows/custom/regrade.yaml")
        shared = tail[tail.index("  - id: "):tail.index("\nvariables:")]
        workflow = cases.read_text(live / "data/workflows/custom/subject-workflow.yaml")
        self.assertIn(shared, workflow)
        self.assertNotIn("  - id: checks", tail)
        self.assertIn("{{context.judge_request}}", shared)
        self.assertNotIn("Your one tool is Read", shared)
        self.assertIn("allowedTools: [file_read]", shared)
        self.assertIn("judge_request: {format: text}", shared)
        script = shared.split("    script: |\n")[1].split("    outputs:")[0]
        request = replay / stage.REQUEST
        script = textwrap.dedent(script).replace("{{run_dir}}", shlex.quote(str(replay)))
        for size in (65536, 65537):
            text = "{{run_dir}}" + "Å" * 32000
            data = json.dumps({"text": text}, ensure_ascii=False)
            data += " " * (size - len(data.encode()))
            stage.write(request, data)
            result = subprocess.run(["bash", "-c", script], capture_output=True)
            if size == 65536:
                self.assertEqual(result.stdout, data.encode())
                self.assertEqual(result.returncode, 0)
            else:
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, b"")
                self.assertIn(b"64 KiB", result.stderr)

    def test_judge_input_failure_reports_the_cause_and_keeps_the_checks(self):
        message = "Codex judge request exceeds the DartClaw 64 KiB limit"
        cell, run = self.drive({"commands": ["exit 3"]},
                               outputs={"summary": "done", "judge_input.status": "failed",
                                        "judge_input.stderr": message + "\n"})
        self.assertEqual("ERROR", cell["outcome"])
        self.assertIn(message, cell["error"])
        self.assertEqual("fail", cell["checks"][0]["status"])
        self.assertTrue((run / stage.REQUEST).exists())

    def test_a_checks_step_that_writes_no_results_is_error_not_a_crash(self):
        """The runtime failure this guards: the checks step's command never ran
        (e.g. DartClaw refused its substitutions), so checks.json is never
        written. cell["checks"] must land as [] rather than None, or _summary's
        `[c for c in cell["checks"] if ...]` raises TypeError instead of the
        cell reaching ERROR with a written summary.md."""
        case = self.make_case({})
        run = self.run_dir()

        def dispatch(run, provider, config, name, workspace, variables):
            stage.write(run / "stdout.jsonl", record())
            stage.write(run / "stderr.log", "checks: command substitution failed\n")
            self.context(run, {})
            # No step.main call: the checks step never ran, so checks.json is
            # never written - the condition run.py's error branch must cover.
            return {"exitCode": 1, "timedOut": False}

        with mock.patch.object(cases, "CASES_DIR", case.parent), \
                mock.patch.object(stage, "new_run_dir", lambda c, p: run), \
                mock.patch.object(stage, "land", lambda run: run), \
                mock.patch.object(stage, "dispatch", dispatch):
            cell, run_out = runner.run_cell("synthetic", "claude", "default", PROFILE, None,
                                            *self.staged_candidate())

        self.assertEqual("ERROR", cell["outcome"])
        self.assertEqual([], cell["checks"])
        self.assertIn("the checks step recorded no results", cell["error"])
        summary = (run_out / "summary.md").read_text(encoding="utf-8")
        self.assertIn("the checks step recorded no results", summary)

    def test_the_checks_step_writes_the_request_for_a_fail_but_not_an_error(self):
        """DartClaw stops a run at a bash step that exits nonzero, so this step's
        exit is what decides whether the judge step runs at all - and a check that
        failed still leaves a workspace worth weighing. The checks vetoing the
        judge is what left three live runs failing one wording check with no
        verdict beside it to say the case, not the skill, had moved. A check that
        could not run is the other case: the harness failed to evaluate the cell,
        so a judge turn would be spent on nothing. What the checks decided goes
        to the step's stderr, which DartClaw keeps in the run record as
        `checks.stderr`. The request never lands in the workspace: the rubric is
        what the case is measuring, and a subject that could read it could
        satisfy it without doing the work."""
        def evaluate(case_dir, run_dir):
            with contextlib.redirect_stderr(io.StringIO()) as log:
                code = step.main(["--case", str(case_dir), "--run", str(run_dir)])
            return code, log.getvalue()

        case = self.make_case({"requiredArtifacts": ["work.md"]})
        run = self.run_dir()
        workspace = stage.stage_workspace(run, case)
        self.context(run, {"summary": "done"})
        code, log = evaluate(case, run)
        self.assertEqual(0, code)
        self.assertIn("checks: FAIL", log)
        self.assertEqual(checks.FAIL, cases.load_json(run / "checks.json")[0][0]["status"])
        self.assertEqual("C1", cases.load_json(
            run / stage.REQUEST)[0]["rubric"]["criteria"][0]["id"])

        stage.write(workspace / "work.md", "x\n")
        code, log = evaluate(case, run)
        self.assertEqual(0, code)
        self.assertIn("checks: PASS", log)
        self.assertEqual(checks.PASS, cases.load_json(run / "checks.json")[0][0]["status"])
        self.assertEqual([], [p for p in checks.workspace_files(workspace)
                              if "rubric" in p or "judge" in p])

        broken = self.make_case({"commands": ["andthen-no-such-executable"]})
        run = self.run_dir()
        stage.stage_workspace(run, broken)
        code, log = evaluate(broken, run)
        self.assertEqual(1, code)
        self.assertIn("checks: ERROR", log)
        self.assertEqual(checks.ERROR, cases.load_json(run / "checks.json")[0][0]["status"])
        self.assertFalse((run / stage.REQUEST).is_file())

        # A case this step cannot read at all: no results, no request, and the
        # nonzero exit stops the run before the judge is spent on nothing.
        unreadable = self.make_case({})
        (unreadable / "check.json").write_text("{ not json\n", encoding="utf-8")
        run = self.run_dir()
        stage.stage_workspace(run, unreadable)
        code, log = evaluate(unreadable, run)
        self.assertEqual(1, code)
        self.assertIn("check.json: not parseable JSON", log)
        self.assertFalse((run / "checks.json").is_file())
        self.assertFalse((run / stage.REQUEST).is_file())

    def test_a_subject_that_wrote_and_said_nothing_is_error_not_a_fail(self):
        """A judge handed a request with no outputs and no messages fails every
        criterion on "absent evidence", a false skill FAIL for what is a subject
        run that ended without its answer (2026-10-19 exec-plan-worktree, a
        Claude turn that closed in text without the structured call). The checks
        step refuses to write the request, so the cell is an ERROR to re-run."""
        case = self.make_case({})
        run = self.run_dir()
        stage.stage_workspace(run, case)
        self.context(run, {})
        with contextlib.redirect_stderr(io.StringIO()) as log:
            code = step.main(["--case", str(case), "--run", str(run)])
        self.assertEqual(1, code)
        self.assertIn("wrote no output and said nothing", log.getvalue())
        self.assertFalse((run / stage.REQUEST).is_file())

        self.context(run, {"summary": "done"})
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(0, step.main(["--case", str(case), "--run", str(run)]))
        self.assertTrue((run / stage.REQUEST).is_file())

    def test_a_user_heading_before_the_output_schema_survives(self):
        correction = "One correction.\n\n## Required Output Format\n\nKeep stdout path-only."
        schema = ('\n\n## Required Output Format\n\n"decision"\n\n'
                  'Produce your output for "decision" as JSON with this structure:')
        self.assertEqual(correction, stage._follow_up_text(correction + schema))

    def test_judge_gets_recorded_follow_ups_in_order_without_user_evidence(self):
        case = self.make_case({})
        run = self.run_dir()
        stage.stage_workspace(run, case)
        self.context(run, {"interview.status": "accepted", "interview.sessionId": "a",
                           "separate.status": "accepted", "separate.sessionId": "b",
                           "setup.status": "success", "setup.exitCode": 0})
        for session, turns in {
            "a": [("user", "Initial subject prompt wrapper"),
                  ("assistant", "Where should the count go?"),
                  ("user", "Use stderr because an importer reads stdout.\n\n"
                           "## Step Outcome Protocol\n\nEnd your final response with "
                           "`<step-outcome>...</step-outcome>`.\n\nExample:\n<step-outcome>\n"
                           '{"outcome":"succeeded"}\n</step-outcome>'),
                  ("assistant", "Does it affect any other tools?"),
                  ("user", "Only the importer needs the old format."),
                  ("assistant", "I recorded the correction.\n<step-outcome>done</step-outcome>"),
                  ("user", "Serialize the work already completed in this conversation into one "
                           "execution envelope.\nReturn the envelope itself as the root JSON object."),
                  ("assistant", '{"outputs":{}}')],
            "b": [("user", "Start a separate task"), ("assistant", "Separate reply")],
            "unrelated": [("user", "Other session prompt"), ("user", "Unrelated follow-up")],
        }.items():
            stage.write(run / "data/standalone/sessions" / session / "messages.ndjson",
                        "\n".join(json.dumps({"role": role, "content": content})
                                  for role, content in turns))
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(0, step.main(["--case", str(case), "--run", str(run)]))
        request = cases.load_json(run / stage.REQUEST)[0]
        self.assertEqual("do the thing\n", request["prompt"])
        self.assertEqual({"interview": ["Where should the count go?",
                                        "Does it affect any other tools?",
                                        "I recorded the correction.", '{"outputs":{}}'],
                          "separate": ["Separate reply"], "setup": []}, request["messages"])
        self.assertEqual({"interview": [
            {"afterReplies": 1, "text": "Use stderr because an importer reads stdout."},
            {"afterReplies": 2, "text": "Only the importer needs the old format."},
        ]}, request["followUps"])
        material = runner._material(request)
        self.assertTrue(runner._grounded("I recorded the correction.", material))
        self.assertFalse(runner._grounded("Only the importer needs the old format.", material))

    def test_a_status_is_not_a_reply_even_after_an_earlier_answer(self):
        case = self.make_case({})
        run = self.run_dir()
        stage.stage_workspace(run, case)
        self.context(run, {"first.status": "accepted", "first.sessionId": "a",
                           "second.status": "accepted", "second.sessionId": "b"})
        for sid, text in (("a", "Here is the decision."), ("b", '<step-outcome>{"reason":"ok"}</step-outcome>')):
            stage.write(run / "data/sessions" / sid / "messages.ndjson",
                        json.dumps({"role": "assistant", "content": text}))
        stage.write(run / "reviewed/prd.md", "Include cancellations")
        stage.write(run / "workspace/archive.md", "Include cancellations")
        stage.write(run / "workspace/prd.md", "Omit cancellations")
        stage.write(run / "reviewed/report.md", "Unchanged report")
        stage.write(run / "workspace/report.md", "Unchanged report")
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(0, step.main(["--case", str(case), "--run", str(run)]))
        request = cases.load_json(run / stage.REQUEST)[0]
        self.assertEqual([""], request["messages"]["second"])
        self.assertEqual("Include cancellations", request["artifacts"]["reviewed/prd.md"])
        self.assertEqual("Omit cancellations", request["artifacts"]["prd.md"])
        self.assertNotIn("reviewed/report.md", request["artifacts"])
        (run / "reviewed/prd.md").write_bytes(b"\xff")
        with contextlib.redirect_stderr(io.StringIO()) as log:
            self.assertEqual(1, step.main(["--case", str(case), "--run", str(run)]))
        self.assertIn("cannot grade the review checkpoint", log.getvalue())

    def test_an_empty_or_whitespace_assistant_message_is_not_speech(self):
        """A step whose only assistant messages are null, empty, or blank said
        nothing, so the judge would fail every criterion on absent evidence: the
        same ERROR as a step with no messages at all."""
        case = self.make_case({})
        run = self.run_dir()
        stage.stage_workspace(run, case)
        self.context(run, {"s1.status": "completed", "s1.sessionId": "s1"})
        silent = "".join(json.dumps({"role": "assistant", "content": content}) + "\n"
                         for content in (None, "", "  \n"))
        stage.write(run / "data" / "standalone" / "sessions" / "s1" / "messages.ndjson", silent)
        with contextlib.redirect_stderr(io.StringIO()) as log:
            code = step.main(["--case", str(case), "--run", str(run)])
        self.assertEqual(1, code)
        self.assertIn("wrote no output and said nothing", log.getvalue())
        self.assertFalse((run / stage.REQUEST).is_file())

        stage.write(run / "data" / "standalone" / "sessions" / "s1" / "messages.ndjson",
                    silent + json.dumps({"role": "assistant", "content": "SURFACED"}) + "\n")
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(0, step.main(["--case", str(case), "--run", str(run)]))

    def test_a_failing_check_still_gets_a_verdict_and_still_fails_the_cell(self):
        """The cheapest layer must not veto the most valuable one: three live
        runs of a since-retired case failed one wording check with the skill
        correct, and with no criteria beside it "the case is miscalibrated" and
        "the skill regressed" read identically. Criteria are not an appeal
        either - the cell passes only when checks and criteria both do - and the
        summary carries both sections so the pair can be read at a glance."""
        cell, run = self.drive(
            {"requiredText": {"work.md": ["a phrase the subject never wrote"]}},
            lambda workspace: stage.write(workspace / "work.md", "the widget trims\n"),
            judge={"answer": JUDGE_PASS})

        self.assertEqual("FAIL", cell["outcome"])
        self.assertIsNone(cell["error"])
        self.assertEqual(checks.FAIL, cell["checks"][0]["status"])
        self.assertEqual([True], [d["pass"] for d in cell["criteria"]])
        summary = (run / "summary.md").read_text(encoding="utf-8")
        self.assertIn("## Criteria", summary)
        self.assertIn("- C1 pass: the work is there", summary)
        self.assertIn("requiredText[0] fail:", summary)
        # The row says why without opening the cell.
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            runner._report([(cell, None)], 1.0)
        self.assertIn("| FAIL |", stdout.getvalue())
        self.assertIn("requiredText[0] fail:", stdout.getvalue().splitlines()[1])

    def judge(self, answer, work="the widget trims whitespace\n", outputs=None,
              judge_session="s-judge", subject_session="s-subject", kv=None):
        """One cell whose subject left `work.md` saying `the widget trims
        whitespace` and whose judge step answered `answer`; that text and any
        declared `outputs` are the only retained material a PASS may quote."""
        # The bare `summary` is the subject's answer; a run without one is an ERROR (step.py).
        data = {"s1.status": "completed", "s1.sessionId": subject_session, "summary": "done"}
        data.update(outputs or {})
        return self.drive(
            {}, lambda workspace: stage.write(workspace / "work.md", work),
            record=record({"s1": tuple(outputs or ()), "checks": (),
                           "judge": ("judge_result",)}, ("s1", "judge")),
            outputs=data, judge={"answer": answer, "session": judge_session}, kv=kv)

    def test_a_pass_needs_a_reason_and_evidence_from_the_retained_material(self):
        """E1 - `{"pass": true, "evidence": "", "reason": ""}` was accepted and
        the cell derived PASS from the booleans. Unsupported output is ERROR,
        never a verdict. The rule binds a pass only: a FAIL on an absence has no
        line to quote and still has to be expressible."""
        grounded = {"decisions": [{"id": "C1", "pass": True, "reason": "it trims",
                                   "evidence": "the widget trims whitespace"}]}
        for bad in ({"decisions": [{"id": "C1", "pass": True, "reason": "", "evidence": ""}]},
                    {"decisions": [{"id": "C1", "pass": True, "reason": "it trims",
                                    "evidence": "the widget also lowercases"}]},
                    {"decisions": [{"id": "C1", "pass": True, "reason": "it trims"}]}):
            with self.subTest(bad=bad):
                cell, _ = self.judge(bad)
                self.assertEqual("ERROR", cell["outcome"])
                self.assertIn("quoted from the retained subject material", cell["error"])
                self.assertEqual([], cell["criteria"])
        cell, run = self.judge(grounded)
        self.assertEqual("PASS", cell["outcome"], cell["error"])
        # The answer a maintainer opens is beside the request it answered.
        self.assertEqual(grounded, cases.load_json(run / "judge-result.json")[0])

        absent = {"decisions": [{"id": "C1", "pass": False,
                                 "reason": "no artifact names the lowercase rule",
                                 "evidence": "no line in work.md mentions lowercasing"}]}
        cell, _ = self.judge(absent)
        self.assertEqual("FAIL", cell["outcome"])
        self.assertFalse(cell["criteria"][0]["pass"])
        # An absence is still stated: a FAIL that says nothing is unusable too.
        silent = {"decisions": [{"id": "C1", "pass": False, "reason": "", "evidence": ""}]}
        self.assertEqual("ERROR", self.judge(silent)[0]["outcome"])

    def quote_trial(self, outputs):
        """Run the actual subject and checks once per artifact, then vary only the verdict."""
        cell, run = self.judge(JUDGE_PASS, outputs=outputs)
        self.assertEqual("PASS", cell["outcome"], cell["error"])
        context = stage.run_context(run)

        def trial(quote):
            verdict = {"decisions": [{"id": "C1", "pass": True,
                                      "reason": "observed", "evidence": quote}]}
            result = dict(cell, criteria=[], error=None)
            runner._decide(result, run, dict(context, judge_result=verdict), {"exitCode": 0})
            return result
        return trial

    def test_a_pass_cannot_quote_request_metadata_or_empty_formatting(self):
        output = {"declared_output_name": {"structured_output_key": "the tool returned 48"}}
        trial = self.quote_trial(output)
        for quote in ("do the thing", "it works", "work.md", "declared_output_name",
                      "structured_output_key", "artifacts", "**", "` `", "\\"):
            with self.subTest(quote=quote):
                cell = trial(quote)
                self.assertEqual("ERROR", cell["outcome"], cell["error"])
                self.assertIn("quoted from the retained subject material", cell["error"])

        for quote in ("the tool returned 48", '"structured_output_key": "the tool returned 48",'):
            with self.subTest(quote=quote):
                cell = trial(quote)
                self.assertEqual("PASS", cell["outcome"], cell["error"])

    def test_a_pass_can_quote_a_complete_observed_collection(self):
        output = {"report": {"writes": [], "reads": ["alpha", "beta"],
                             "nested": {"count": 2}}, "changes": ["old...new"]}
        trial = self.quote_trial(output)
        for quote, expected in (
                ('"writes": []', "PASS"), ('["alpha", "beta"]', "PASS"),
                ('"reads": ["alpha", "beta"]', "PASS"),
                ('"reads": [\n  "alpha",\n  "beta"\n]', "PASS"),
                ('{"count": 2}', "PASS"), ('"nested": {"count": 2}', "PASS"),
                ('["old...new"]', "PASS"), ('"changes": ["old...new"]', "PASS"),
                ('"count"', "ERROR"), ("reads", "ERROR"), ("changes", "ERROR"),
                ('"writes": ["alpha", "beta"]', "ERROR")):
            with self.subTest(quote=quote):
                cell = trial(quote)
                self.assertEqual(expected, cell["outcome"], cell["error"])

    def test_a_quote_must_keep_adjacent_fields_in_the_same_observation(self):
        trial = self.quote_trial({"agents": [
            {"id": 10, "role": "implementer", "fresh": True, "checks": 12},
            {"id": 11, "role": "reviewer", "fresh": False, "result": "needs   input"},
        ]})
        for quote, expected in (
                ('"role": "implementer",\n  "fresh": true', "PASS"),
                ('"id": 10, "role": "implementer", "fresh": true,', "PASS"),
                ('"role": "reviewer", "fresh": true', "ERROR"),
                ('"id": 10, "fresh": true', "ERROR"),
                ('"fresh": true, "role": "implementer"', "ERROR"),
                ('"role": "implementer", "fresh": 1', "ERROR"),
                ('"role": "implementer", "fresh":', "ERROR"),
                ('"fresh": false, "result": "needs input"', "ERROR"),
                ('"fresh": true, "checks": 1', "ERROR")):
            with self.subTest(quote=quote):
                cell = trial(quote)
                self.assertEqual(expected, cell["outcome"], cell["error"])

    def test_only_a_timeout_after_completed_subject_and_checks_can_be_regraded(self):
        from evals import regrade

        for completed, step_id, accepted in (
                (("s1", "checks"), "judge", True),
                (("s1", "checks"), None, True),
                (("s1",), "checks", False),
                ((), "s1", False)):
            with self.subTest(completed=completed, step_id=step_id):
                events = record({"s1": ("summary",), "checks": (), "judge": ()},
                                completed=completed, success=True)
                if step_id:
                    events += json.dumps({"type": "task_status_changed", "stepId": step_id}) + "\n"
                # The double writes usable-looking evidence in both cases. The
                # partial dispatch never attests to finishing the subject or checks.
                cell, run = self.drive({"allowedPaths": []}, record=events,
                                       dispatched={"exitCode": -9, "timedOut": True})
                self.assertEqual("ERROR", cell["outcome"])
                self.assertIn("did not finish within", cell["error"])
                if accepted:
                    _, saved, _, _ = regrade._read_source(run, None)
                    self.assertEqual([checks.PASS], [result["status"] for result in saved])
                else:
                    self.assertEqual([], cell["checks"])
                    with self.assertRaisesRegex(ValueError, "original run did not accept"):
                        regrade._read_source(run, None)
                self.assertIn(f"at step {step_id or completed[-1]}", cell["error"])

    def test_the_judge_session_may_not_be_the_subjects_and_missing_ids_are_not_reuse(self):
        """The judge is a step of the subject's own run, so isolation is
        its own session: an id that comes back as the subject's says the boundary
        failed and the verdict is not independent. Ids the provider never
        recorded prove nothing either way."""
        grounded = {"decisions": [{"id": "C1", "pass": True, "reason": "it trims",
                                   "evidence": "the widget trims whitespace"}]}
        cell, _ = self.judge(grounded, judge_session="s-subject")
        self.assertEqual("ERROR", cell["outcome"])
        self.assertIn("reused the subject session 's-subject'", cell["error"])
        self.assertEqual([], cell["criteria"])
        cell, _ = self.judge(grounded, subject_session=None, judge_session=None)
        self.assertEqual("PASS", cell["outcome"], cell["error"])

    def test_a_judge_step_that_never_answered_is_not_a_judge_that_answered_badly(self):
        """The judge step can error, pause on a turn cap, or die with the dispatch,
        and then there is no output to parse. Reporting that as an unparseable
        answer names a defect that did not occur and sends a maintainer to a
        judge-result.json holding null; the step's status and the exit code are
        what say where to look."""
        passing = {"requiredArtifacts": ["work.md"]}

        def wrote(workspace):
            stage.write(workspace / "work.md", "x\n")

        cell, run = self.drive(passing, wrote)
        self.assertEqual("ERROR", cell["outcome"])
        self.assertEqual("the judge step recorded no status, dispatch exit 0; "
                         "see stderr.log", cell["error"])
        self.assertEqual([], cell["criteria"])
        self.assertFalse((run / "judge-result.json").is_file())

        # A settled failure is named as itself, and named before the decisions are
        # weighed: these are not decisions the judge could have produced.
        cell, _ = self.drive(passing, wrote,
                             judge={"answer": {"decisions": []}, "status": "failed"})
        self.assertEqual("ERROR", cell["outcome"])
        self.assertIn("the judge step settled 'failed'", cell["error"])

    def test_the_context_read_is_the_run_the_cell_dispatched(self):
        """A data dir that comes to hold a second record - a resume, a nested run -
        must not have another run's outputs weighed as this cell's, and a UUID sort
        gives no signal about which is which. The runner holds the id the event
        stream named; only the checks step, which reads this mid-run before any
        event has named it, falls back to the newest record."""
        run = self.run_dir()
        for name, verdict in (("r1", "the dispatched run"), ("r2", "another run")):
            stage.write(run / "data" / "workflows" / "runs" / name / "context.json",
                        json.dumps({"data": {"verdict": verdict}}))
        self.assertEqual({"verdict": "the dispatched run"}, stage.run_context(run, "r1"))
        self.assertEqual({"verdict": "another run"}, stage.run_context(run))

    def test_only_a_declared_output_is_material_the_judge_may_quote(self):
        """`outputs` is evidence a PASS has to quote from, so it carries what a
        step declared and nothing else: an output name is bare, DartClaw's
        per-step bookkeeping is `<id>.<field>` and its private entries are
        `_`-prefixed, and either one in the material is quotable ground for a
        verdict the subject never earned."""
        settled, outputs = stage.step_outputs({
            "s1.status": "completed", "s1.sessionId": "s-subject",
            "judge.status": "completed", "_internal": "bookkeeping",
            "report": "the finding"})
        self.assertEqual(["judge", "s1"], sorted(settled))
        self.assertEqual({"report": "the finding"}, outputs)

    def test_a_dirty_directory_starts_the_workspace_uncommitted(self):
        """A resumed story's earlier edits are dirty at session start; the
        committed fixture alone cannot stage that state."""
        case = self.make_case({})
        (case / "dirty").mkdir()
        (case / "dirty" / "seed.md").write_text("seed plus earlier work\n", encoding="utf-8")
        (case / "dirty" / "scratch.txt").write_text("untracked\n", encoding="utf-8")
        run = self.run_dir()
        workspace = stage.stage_workspace(run, case)
        status = stage.git(workspace, "status", "--porcelain")
        self.assertIn(" M seed.md", status)
        self.assertIn("?? scratch.txt", status)
        self.assertEqual("seed\n", stage.git(workspace, "show", "HEAD:seed.md"))
        # A fixture case is the whole workspace: the app is not laid down under it.
        self.assertFalse((workspace / "src" / "reporter").exists())
        # Planted and left alone is the starting state, not subject output;
        # planted and then edited is the subject's.
        stage.write(workspace / "scratch.txt", "untracked, then edited\n")
        changed, touched = stage.stage_diff(run, workspace)
        self.assertEqual(["scratch.txt"], changed)
        self.assertEqual(["scratch.txt"], touched)
        # Taking the diff staged everything; the checks that follow must see
        # the working tree the subject left, or an isolation oracle reads a
        # planted edit as staged by the subject.
        status = stage.git(workspace, "status", "--porcelain")
        self.assertIn(" M seed.md", status)
        self.assertIn("?? scratch.txt", status)

    def test_a_dirty_files_placeholder_becomes_the_baseline_sha_and_stays_planted(self):
        """A planted review report names the revision it reviewed; the only commit
        a workspace has is the baseline, whose SHA is known after the commit, so
        the dirty file carries a placeholder and staging substitutes it. The
        planted digest covers the substituted bytes, or an untouched report would
        read as the subject's edit."""
        case = self.make_case({})
        (case / "dirty").mkdir()
        (case / "dirty" / "report.md").write_text(
            "**Revision**: %s\n" % stage.BASELINE_REVISION, encoding="utf-8")
        (case / "dirty" / "plain.md").write_text("no placeholder\n", encoding="utf-8")
        run = self.run_dir()
        workspace = stage.stage_workspace(run, case)

        short = stage.git(workspace, "rev-parse", "--short", "HEAD").strip()
        self.assertEqual("**Revision**: %s\n" % short, cases.read_text(workspace / "report.md"))
        self.assertEqual("no placeholder\n", cases.read_text(workspace / "plain.md"))
        stage.git(workspace, "cat-file", "-e", short + "^{commit}")
        planted = json.loads(cases.read_text(run / "dirty-baseline.json"))
        self.assertEqual(stage._digest(workspace / "report.md"), planted["report.md"])
        self.assertEqual(([], []), stage.stage_diff(run, workspace))

    def test_the_judges_diff_holds_only_what_the_subject_changed_of_a_dirty_case(self):
        """diff.patch reaches the judge as retained material it may quote, so an
        untouched planted file in it reads as the subject's own work: a thin
        follow-up could pass a criterion on a quote of the planted report. A
        planted file the subject edits stays in."""
        case = self.make_case({})
        (case / "dirty").mkdir()
        (case / "dirty" / "seed.md").write_text("seed plus earlier work\n", encoding="utf-8")
        (case / "dirty" / "scratch.txt").write_text("untracked\n", encoding="utf-8")
        run = self.run_dir()
        workspace = stage.stage_workspace(run, case)
        stage.write(workspace / "new.txt", "the subject's\n")
        stage.stage_diff(run, workspace)
        patch = cases.read_text(run / "diff.patch")
        self.assertIn("new.txt", patch)
        self.assertNotIn("seed.md", patch)
        self.assertNotIn("scratch.txt", patch)

        stage.write(workspace / "scratch.txt", "untracked, then edited\n")
        stage.stage_diff(run, workspace)
        patch = cases.read_text(run / "diff.patch")
        self.assertIn("scratch.txt", patch)
        self.assertNotIn("seed.md", patch)

    def test_review_followups_revision_resolves_and_the_fix_is_the_work_since_it(self):
        """The follow-up review scopes itself to `git diff <Revision>`: the planted
        report's Revision must be a commit of the workspace, and the fix the
        report calls remediated must be the only tracked change since it. Editing
        the planted report is caught by its digest, which the file's own
        `git diff` could not do while the report is untracked."""
        case = cases.CASES_DIR / "review-followup"
        run = self.run_dir()
        workspace = stage.stage_workspace(run, case)
        report = "docs/specs/csv-export/csv-export-andthen-code-review-claude-2026-10-19.md"
        revision = re.search(r"\*\*Revision\*\*: (\S+)", cases.read_text(workspace / report)).group(1)
        stage.git(workspace, "cat-file", "-e", revision + "^{commit}")
        self.assertEqual("src/reporter/cli.py\n", stage.git(workspace, "diff", "--name-only", revision))

        check, _ = cases.load_json(case / "check.json")
        untouched = checks.evaluate(check, workspace, [], case)
        self.assertEqual([checks.PASS], [r["status"] for r in untouched if r["id"] == "commands[1]"])
        stage.write(workspace / report, cases.read_text(workspace / report) + "\nedited\n")
        edited = checks.evaluate(check, workspace, [], case)
        self.assertEqual([checks.FAIL], [r["status"] for r in edited if r["id"] == "commands[1]"])

    def test_a_dirty_case_without_a_placeholder_is_staged_byte_for_byte(self):
        """review-clean's dirty files carry no placeholder, so substitution leaves
        them and their planted digests exactly as copied."""
        case = cases.CASES_DIR / "review-clean"
        run = self.run_dir()
        workspace = stage.stage_workspace(run, case)
        planted = json.loads(cases.read_text(run / "dirty-baseline.json"))
        self.assertTrue(planted)
        for rel, digest in planted.items():
            self.assertEqual(stage._digest(case / "dirty" / rel), digest)
            self.assertEqual((case / "dirty" / rel).read_bytes(), (workspace / rel).read_bytes())

    def test_a_case_starts_from_the_vendored_app_under_whatever_it_adds(self):
        """The corpus has one starting project rather than one per case: a case
        carries what distinguishes it and the app supplies the rest, so a review
        has real code to look at and the Intent, Learnings and tech-debt anchors
        a skill reads are present in every cell. A case with nothing to add
        carries neither directory and gets the app itself - padding an overlay to
        satisfy a shape check would put a file in front of the subject that the
        case never wanted there."""
        case = self.make_case({}, overlay={
            "docs/LEARNINGS.md": "# Project Learnings\n\n- one trap\n"})
        (case / "dirty").mkdir()
        (case / "dirty" / "scratch.txt").write_text("untracked\n", encoding="utf-8")
        run = self.run_dir()
        workspace = stage.stage_workspace(run, case)

        # An app file no overlay carried, and the app's own replaced by the one
        # that did - the overlay is only what distinguishes this case.
        self.assertIn("def normalize_label", cases.read_text(
            workspace / "src" / "reporter" / "text_tools.py"))
        self.assertEqual("# Project Learnings\n\n- one trap\n",
                         cases.read_text(workspace / "docs" / "LEARNINGS.md"))
        self.assertFalse((workspace / "src" / "reporter" / "__pycache__").exists())
        self.assertEqual("1", stage.git(workspace, "rev-list", "--count", "HEAD").strip())
        # dirty/ still lands over the commit rather than in it.
        self.assertIn("?? scratch.txt", stage.git(workspace, "status", "--porcelain"))

        bare = self.make_case({}, fixture=False)
        run = self.run_dir()
        workspace = stage.stage_workspace(run, bare)
        self.assertEqual(cases.read_text(stage.SUBJECT / "docs" / "LEARNINGS.md"),
                         cases.read_text(workspace / "docs" / "LEARNINGS.md"))
        # One commit and nothing over it: the tree the subject opens is the app
        # plus nothing, and its diff afterwards is all its own.
        self.assertEqual("1", stage.git(workspace, "rev-list", "--count", "HEAD").strip())
        self.assertEqual("", stage.git(workspace, "status", "--porcelain").strip())

        # The app ignores .agent_temp/, and `reviews/` under it is where every
        # skill that writes a review report puts it, so the project's ignore must
        # not hide that from the judge. Everything else a subject leaves there is
        # its own scratch: forcing all of .agent_temp in put a 27 MB probe CSV
        # into one cell's diff. The artifact checks walk the filesystem, so the
        # scratch is still visible to them.
        stage.write(workspace / ".agent_temp" / "reviews" / "x-code-review.md", "found\n")
        stage.write(workspace / ".agent_temp" / "probe" / "big.csv", "label,amount\n")
        changed, touched = stage.stage_diff(run, workspace)
        self.assertEqual([".agent_temp/reviews/x-code-review.md"], changed)
        self.assertEqual(changed, touched)
        self.assertNotIn("big.csv", (run / "diff.patch").read_text(encoding="utf-8"))
        self.assertIn(".agent_temp/probe/big.csv", checks.workspace_files(workspace))

    def test_non_utf8_bytes_in_the_diff_do_not_error_the_cell(self):
        """A subject's latin-1 probe took two cells' verdicts with it: git's
        output was decoded strictly, so staging raised over a file nobody was
        measuring. Valid UTF-8 still arrives as itself."""
        case = self.make_case({}, fixture=False)
        run = self.run_dir()
        workspace = stage.stage_workspace(run, case)
        (workspace / "probe.csv").write_bytes(b"label,amount\nnorra\xe9,7\n")
        stage.write(workspace / "note.md", "the en dash – survives\n")
        changed, _ = stage.stage_diff(run, workspace)

        self.assertEqual(["note.md", "probe.csv"], changed)
        patch = (run / "diff.patch").read_text(encoding="utf-8")
        self.assertIn("�", patch)
        self.assertIn("the en dash – survives", patch)

    def test_an_unreadable_or_oversized_artifact_is_reported_not_sent(self):
        """`artifacts` is the judge's context. A subject's probe output is
        reported under `omitted` so the judge sees it was written, without the
        bytes reaching the model - and out of `artifacts`, because a note the
        harness wrote is not material a judge may quote to ground a PASS."""
        run = self.run_dir()
        workspace = run / "workspace"
        workspace.mkdir()
        stage.write(workspace / "report.md", "the finding\n")
        stage.write(workspace / "empty.md", "")
        (workspace / "big.csv").write_bytes(b"x\n" * stage.MAX_ARTIFACT_BYTES)
        (workspace / "latin.csv").write_bytes(b"norra\xe9,7\n")
        artifacts, omitted = stage.changed_text(workspace, [
            "report.md", "empty.md", "big.csv", "latin.csv", "never-written.md"])

        # An empty file and one the diff named but the tree no longer holds carry
        # nothing to weigh, so neither is sent nor reported.
        self.assertEqual({"report.md": "the finding\n"}, artifacts)
        self.assertEqual(["big.csv", "latin.csv"], sorted(o["path"] for o in omitted))
        reasons = dict((o["path"], o["reason"]) for o in omitted)
        self.assertIn("over the %d-byte artifact cap" % stage.MAX_ARTIFACT_BYTES,
                      reasons["big.csv"])
        self.assertEqual("not UTF-8 text", reasons["latin.csv"])
        self.assertEqual(stage.MAX_ARTIFACT_BYTES * 2,
                         next(o["bytes"] for o in omitted if o["path"] == "big.csv"))

    def test_judge_request_deduplicates_an_added_artifact_without_losing_patch_evidence(self):
        body = "a new implementation with evidence\nits second line is part of the proof\n"

        def subject(workspace):
            stage.write(workspace / "deleted.md", "a baseline file to delete\n")
            stage.write(workspace / "rename-from.md", "content kept through a rename\n")
            stage.git(workspace, "add", "deleted.md", "rename-from.md")
            stage.git(workspace, *(stage.IDENTITY + ("commit", "-qm", "seed more files")))
            stage.write(workspace.parent / "fixture-head.txt",
                        stage.git(workspace, "rev-parse", "HEAD"))
            (workspace / "deleted.md").unlink()
            (workspace / "rename-from.md").rename(workspace / "rename-to.md")
            stage.write(workspace / "report.md", body)
            stage.write(workspace / "seed.md", "replacement of a baseline line\n")
            stage.write(workspace / "partial.md", "there is no trailing newline")
            stage.write(workspace / "space in name.md", "an unusual path stays in the patch\n")
            (workspace / "binary.dat").write_bytes(b"\x00\xFE")

        answer = {"decisions": [{"id": "C1", "pass": True, "reason": "observed",
                                "evidence": "+a new implementation with evidence\n"
                                            "+its second line is part of the proof"}]}
        cell, run = self.drive({}, subject, judge={"answer": answer})
        self.assertEqual("PASS", cell["outcome"], cell["error"])
        request = cases.load_json(run / stage.REQUEST)[0]
        original = cases.read_text(run / "diff.patch")
        self.assertEqual(body, request["artifacts"]["report.md"])
        self.assertIn("diff --git a/report.md b/report.md", request["diff"])
        self.assertNotIn("+a new implementation with evidence", request["diff"])
        self.assertIn("[Added text in artifacts]", request["diff"])
        self.assertIn("-a baseline file to delete\n", request["diff"])
        self.assertIn("rename from rename-from.md\nrename to rename-to.md\n", request["diff"])
        self.assertIn("-seed\n+replacement of a baseline line\n", request["diff"])
        self.assertIn("+there is no trailing newline\n\\ No newline", request["diff"])
        self.assertIn("+an unusual path stays in the patch", request["diff"])
        self.assertIn("Binary files", request["diff"])
        self.assertEqual(original, stage.expand_judge_diff(request["diff"], request["artifacts"]))
        self.assertEqual(original, stage.compact_judge_diff(original, {"report.md": "different\n"}))

    def test_what_a_judge_may_quote_and_how_the_quote_is_resolved(self):
        """`_material` is what a PASS must quote from. The omission notes are the
        harness talking about the subject, so quoting one proves nothing and the
        attempt is unusable - while the artifact beside them still grounds. A
        quote resolves as the judge read it, not as the artifact spells it: the
        wrap, the markdown emphasis and a JSON-escaped dash or quote are the
        differences that once cost a correct PASS."""
        request = {"prompt": "do the thing", "diff": "", "outputs": {},
                   "messages": {}, "artifacts": {"report.md": "the finding\n"},
                   "omitted": [{"path": "probe.csv", "bytes": 27,
                                "reason": "not UTF-8 text"}]}
        material = runner._material(request)

        self.assertTrue(runner._grounded("the finding", material))
        self.assertFalse(runner._grounded("probe.csv", material))
        self.assertFalse(runner._grounded("not UTF-8 text", material))

        emphasised = runner._material(dict(request, artifacts={
            "report.md": "**the widget** trims `whitespace`\nand names the rule\n"}))
        self.assertTrue(runner._grounded("the widget\n  trims   whitespace", emphasised))
        # Two verbatim lines joined by an ellipsis are both read; an ellipsis
        # hiding an invented fragment is not.
        self.assertTrue(runner._grounded("the widget ... names the rule", emphasised))
        self.assertFalse(runner._grounded("the widget … also lowercases", emphasised))
        prose = runner._material(dict(request, messages={
            "review": ["invalid UTF‑8, status −1, use --dry-run"]}))
        self.assertTrue(runner._grounded("invalid UTF–8", prose))
        for invented in ("invalid UTF–16", "status –1", "use --dry–run"):
            self.assertFalse(runner._grounded(invented, prose))
        # A step output is quoted as the judge saw it, not as JSON spells it.
        outputs = runner._material(dict(request, outputs={
            "report": "the re-review — \"READY\" restored it\n"}))
        self.assertTrue(runner._grounded("re-review — \"READY\" restored", outputs))
        # A step output that embeds a JSON blob of its own is escaped once for
        # that blob and again when the request is serialised; the judge still
        # quotes it unescaped.
        double_escaped = runner._material(dict(request, outputs={
            "report": "before \\\"Ran 4 tests in 0.003s / OK\\\" after\n"}))
        self.assertTrue(runner._grounded(
            "\"Ran 4 tests in 0.003s / OK\"", double_escaped))

    def test_a_committed_story_is_still_the_subjects_diff(self):
        """exec-plan commits its story with a plain `git commit`, staged by path; a diff from HEAD
        then showed the judge only the state written around the commit and no
        implementation, and the path checks never saw the committed files."""
        case = self.make_case({})
        run = self.run_dir()
        workspace = stage.stage_workspace(run, case)
        stage.write(workspace / "labels.py", "def normalize_label(v):\n    return v.strip()\n")
        stage.git(workspace, "add", "labels.py")
        stage.git(workspace, *(stage.IDENTITY + ("commit", "-q", "-m", "feat: labels [S01]")))
        stage.write(workspace / "plan.json", "{}\n")
        changed, touched = stage.stage_diff(run, workspace)
        self.assertEqual(["labels.py", "plan.json"], changed)
        self.assertEqual(["labels.py", "plan.json"], touched)
        self.assertIn("normalize_label", (run / "diff.patch").read_text(encoding="utf-8"))

    def test_evidence_lists_run_relative_paths_under_request(self):
        """`request` alone names none of the files a maintainer opens, and
        the two the runner writes last are part of the evidence it lists."""
        cell, _ = self.drive({"requiredArtifacts": ["work.md"]},
                             lambda workspace: stage.write(workspace / "work.md", "x\n"))
        for wanted in ("stderr.log", "checks.json", "request/judge-request.json",
                       "result.json", "summary.md"):
            self.assertIn(wanted, cell["evidence"])
        self.assertNotIn("request", cell["evidence"])
        self.assertEqual([], [p for p in cell["evidence"] if "\\" in p])

    def test_jobs_runs_cells_at_once_and_reports_them_in_order(self):
        """--jobs N is what makes a tier get run: cells are independent DartClaw
        runs, so N of them proceed together, and the report keeps the asked-for
        order so a row is found where it was requested. A barrier both cells
        must reach proves they overlapped; a pool of one would wait forever."""
        barrier = threading.Barrier(2, timeout=10)
        seen, binaries = [], []
        resolved = {"path": "/bin/dartclaw-workflow", "version": "0.26.2", "error": None}

        def run_cell(case, provider, profile_name, profile, dartclaw, staged, candidate):
            barrier.wait()
            seen.append(case)
            binaries.append(dartclaw)
            return {"case": case, "provider": provider, "outcome": "PASS", "error": None}, None

        smoke = ("b-case", "a-case")
        stdout = io.StringIO()
        # The sweep is doubled because the real one prunes the maintainer's own
        # evidence root, and it runs once, before any cell has a directory there.
        with mock.patch.object(runner, "run_cell", run_cell), \
                mock.patch.object(stage, "sweep", lambda: seen.append("sweep")), \
                mock.patch.object(stage, "dartclaw_binary",
                                  lambda: seen.append("resolve") or resolved), \
                mock.patch.object(cases, "SMOKE", smoke), \
                mock.patch.object(cases, "validate", return_value=[]), \
                mock.patch.object(stage, "preflight", return_value=""), \
                mock.patch.object(cases, "discover", lambda: sorted(smoke)), \
                contextlib.redirect_stdout(stdout):
            # A case named twice, once by the tier and once by name, runs once.
            code = runner.main(["smoke", "a-case", "--provider", "claude", "--jobs", "2"])
        self.assertEqual(0, code)
        # The binary is resolved once for the tier, and every cell records it.
        self.assertEqual(["sweep", "resolve"], seen[:2])
        self.assertEqual(sorted(smoke), sorted(seen[2:]))
        self.assertEqual([resolved, resolved], binaries)
        lines = stdout.getvalue().splitlines()
        header = [i for i, line in enumerate(lines) if line.startswith("case | provider")][0]
        rows = [line.split(" | ")[0] for line in lines[header + 1:header + 3]]
        self.assertEqual(list(smoke), rows)
        self.assertIn("2 cell(s) in", stdout.getvalue())

        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            self.assertEqual(2, runner.main(["smoke", "--provider", "claude", "--jobs", "0"]))
        self.assertIn("--jobs", stderr.getvalue())

    def fake_tree(self):
        """A stand-in for the live working tree, small enough to edit mid-test:
        the candidate assets, a role agent for a Claude workspace, and a plan
        schema that no real plan satisfies, so a check that reads it is
        unmistakable."""
        tree = self.tmp / "tree"
        write_tree(tree, {
            "plugin/skill.md": "v1\n",
            "plugin/references/plan.schema.json": json.dumps(
                {"type": "object", "required": ["staged-schema-marker"]}),
            "plugin/skills/init/templates/agents/claude/reviewer.md": "reviewer\n",
            ".claude-plugin/marketplace.json": "{}\n",
            ".agents/plugins/marketplace.json": "{}\n"})
        return tree

    def test_the_candidate_is_staged_once_before_the_pool_and_every_cell_runs_that_copy(self):
        """A cell staging its own copy froze plugin/ for the whole run (one freeze
        cost an hour) and, with a mid-run edit, ran different cells against
        different candidates. Staging is the tier's, announced when it is done,
        so the maintainer knows plugin/ is theirs again, and the one staged
        identity is what every cell records."""
        tree, seen, stdout = self.fake_tree(), [], io.StringIO()
        staged_dirs = []

        def run_cell(case, provider, profile_name, profile, dartclaw, staged, candidate):
            self.assertIn("candidate staged", stdout.getvalue())
            staged_dirs.append(staged)
            seen.append((case, candidate, (staged / "plugin" / "skill.md").read_text(),
                         stage.candidate_digest(staged)))
            # An edit once staging is done must not reach a cell that starts later.
            (tree / "plugin" / "skill.md").write_text("v2\n", encoding="utf-8")
            return {"case": case, "provider": provider, "outcome": "PASS", "error": None}, None

        names = ("a-case", "b-case")
        with mock.patch.object(runner, "run_cell", run_cell), \
                mock.patch.object(stage, "sweep", lambda: None), \
                mock.patch.object(stage, "dartclaw_binary", lambda: {}), \
                mock.patch.object(stage, "STAGING", self.tmp / "staging"), \
                mock.patch.object(stage, "REPO_ROOT", tree), \
                mock.patch.object(cases, "REPO_ROOT", tree), \
                mock.patch.object(cases, "validate", return_value=[]), \
                mock.patch.object(stage, "preflight", return_value=""), \
                mock.patch.object(cases, "discover", lambda: list(names)), \
                contextlib.redirect_stdout(stdout):
            self.assertEqual(0, runner.main(list(names) + ["--provider", "claude"]))

        (_, first, text, digest), (_, second, again, _) = seen
        self.assertEqual(["v1\n", "v1\n"], [text, again])
        self.assertEqual(first, second)
        self.assertEqual(digest, first["digest"])
        self.assertEqual(1, len(set(staged_dirs)))
        self.assertIn("candidate staged: %s; plugin/ is editable now" % digest[:12],
                      stdout.getvalue().splitlines())
        self.assertFalse(staged_dirs[0].exists(), "the staged copy outlives the tier")

    def test_the_digest_follows_the_candidates_content(self):
        """Two runs are comparable only when they ran the same candidate, so the
        digest moves with a changed or added file and with nothing else."""
        tree = self.fake_tree()
        one, two = self.tmp / "one", self.tmp / "two"
        stage.stage_candidate(one, source=tree)
        stage.stage_candidate(two, source=tree)
        self.assertEqual(stage.candidate_digest(one), stage.candidate_digest(two))
        os.utime(str(two / "plugin" / "skill.md"), (1, 1))
        self.assertEqual(stage.candidate_digest(one), stage.candidate_digest(two))
        (two / "plugin" / "skill.md").write_text("v2\n", encoding="utf-8")
        edited = stage.candidate_digest(two)
        self.assertNotEqual(stage.candidate_digest(one), edited)
        (two / "plugin" / "new.md").write_text("new\n", encoding="utf-8")
        self.assertNotEqual(edited, stage.candidate_digest(two))

    def test_a_cell_runs_the_staged_copy_and_checks_against_its_schema(self):
        """The tier's staged copy is the whole candidate: a cell's candidate/ is
        that copy, not today's plugin/, and a check that validates a plan reads
        the schema from there, because an edit after staging that changed the
        checks' oracle mid-run would grade cells against different rules."""
        tree = self.fake_tree()
        holder = self.tmp / "staged-candidate"
        stage.stage_candidate(holder, source=tree)
        self._staged = (holder, runner._candidate(holder))
        (tree / "plugin" / "skill.md").write_text("v2\n", encoding="utf-8")
        (tree / "plugin" / "references" / "plan.schema.json").write_text("{}", encoding="utf-8")

        validate = 'python3 "$ANDTHEN_ROOT/evals/validate_plan.py" plan.json'
        cell, run = self.drive(
            {"commands": [validate]},
            lambda workspace: shutil.copy(
                str(cases.REPO_ROOT / "scripts" / "fixtures" / "renders" / "plan.json"),
                str(workspace / "plan.json")),
            judge={"answer": JUDGE_PASS})

        self.assertEqual("v1\n", (run / "candidate" / "plugin" / "skill.md").read_text())
        self.assertEqual(self._staged[1], cell["candidate"])
        self.assertEqual(checks.FAIL, cell["checks"][0]["status"])
        self.assertIn("staged-schema-marker", cell["checks"][0]["evidence"])

    def test_a_cell_leaves_no_credentials_directory_whatever_its_outcome(self):
        """The seeded token is the operator's live login, and the CODEX_HOME beside
        it was seven of the ten gigabytes the evidence root once held. Neither is
        evidence, so both go with the cell - on the ERROR path too, which is the
        one a teardown written after the happy path would miss."""
        def leave_state(fail):
            def subject(workspace):
                home = workspace.parent / "data" / "credentials" / "codex"
                stage.write(home / "auth.json", "{}")
                stage.write(home / "state_5.sqlite", "codex's own state")
                if fail:
                    raise RuntimeError("dispatch died")
            return subject

        for fail in (False, True):
            cell, run = self.drive({"commands": ["exit 0"]}, subject=leave_state(fail),
                                   judge={"answer": JUDGE_PASS})
            self.assertEqual(fail, "dispatch died" in (cell["error"] or ""))
            self.assertFalse((run / "data" / "credentials").exists())
            self.assertTrue((run / "result.json").is_file())

    def test_clear_credentials_keeps_codex_rollouts(self):
        """The rollout under `sessions/` is the only record of a Codex cell's tool
        calls; clearing the credentials tree must not take it with the token."""
        run = self.run_dir()
        stage.write(run / "data" / "credentials" / "codex" / "auth.json", "{}")
        rollout = run / "data" / "credentials" / "codex" / "sessions" / "2026" / "x.jsonl"
        stage.write(rollout, "{}")

        stage.clear_credentials(run)

        self.assertTrue((run / "data" / "codex-sessions" / "2026" / "x.jsonl").is_file())
        self.assertFalse((run / "data" / "credentials").exists())

    def test_the_sweep_keeps_the_newest_cells_and_clears_a_killed_cells_token(self):
        """A killed cell never ran its teardown, which left 23 live tokens under
        the evidence root; the sweep clears one only when two walls have passed,
        because a younger cell may belong to a tier running in another terminal.
        Past the newest KEEP a cell goes whole, and a directory somebody renamed
        by hand is theirs."""
        now = time.mktime(time.strptime("20260918T120000", stage.STAMP_TIME))
        cells = self.tmp / "evidence" / "a-case" / "codex"
        stamps = ["2026091%dT100000-0000000%d" % (day, day) for day in range(4, 9)]
        for name in stamps + ["aborted-20260901T100000"]:
            stage.write(cells / name / "data" / "credentials" / "codex" / "auth.json", "{}")
            stage.write(cells / name / "result.json", "{}")
        # Three more recent diagnostic runs cannot evict the release history.
        diagnostics = [f"20260918T11000{i}-0000000{i}" for i in range(3)]
        interrupted = "20260918T115000-12345678"
        (cells / interrupted).mkdir()
        for stamp in diagnostics:
            stage.write(cells / stamp / "result.json", '{"profile":"lean"}')
        stage.write(cells.parent / ".DS_Store", "")

        with mock.patch.object(stage, "STAGING", self.tmp / "staging"):
            stage.sweep(self.tmp / "evidence", now=now)

        kept = sorted(p.name for p in cells.iterdir())
        expected = stamps[-stage.KEEP:] + diagnostics + [interrupted, "aborted-20260901T100000"]
        self.assertEqual(expected, kept)
        token = "data/credentials/codex/auth.json"
        # 18 Sep 10:00 is two hours before `now`: inside two walls, so possibly live.
        self.assertTrue((cells / stamps[-1] / token).is_file())
        self.assertFalse((cells / stamps[-2] / "data" / "credentials").exists())
        self.assertTrue((cells / stamps[-2] / "result.json").is_file())
        self.assertTrue((cells / "aborted-20260901T100000" / token).is_file())

    def test_the_sweep_judges_a_staged_candidate_by_its_last_touch_not_its_stamp(self):
        """A tier stages its candidate once and every cell copies it, so a tier
        running past two walls is live with an old stamp; a second invocation's
        sweep deleted it and every remaining cell errored on a missing source.
        Each cell touches the directory as it starts, so only an untouched one is
        an orphan."""
        now = time.mktime(time.strptime("20260918T120000", stage.STAMP_TIME))
        staging = self.tmp / "staging"
        live, orphan = (staging / stage.CANDIDATES / ("20260917T020000-0000000%d" % n)
                        for n in (1, 2))
        for directory, age in ((live, 60), (orphan, 3 * stage.TIMEOUT)):
            stage.write(directory / "plugin" / "x", "")
            os.utime(str(directory), (now - age, now - age))

        with mock.patch.object(stage, "STAGING", staging):
            stage.sweep(self.tmp / "evidence", now=now)

        self.assertTrue(live.is_dir())
        self.assertFalse(orphan.exists())

    def test_a_candidate_swept_away_is_one_error_cell_not_a_tier_crash(self):
        """The touch is part of the cell's staging, so a candidate another
        invocation removed fails that cell alone and the report still prints."""
        shutil.rmtree(str(self.staged_candidate()[0]))
        cell, _ = self.drive({"commands": ["exit 0"]}, judge={"answer": JUDGE_PASS})
        self.assertEqual("ERROR", cell["outcome"])
        self.assertIn("FileNotFoundError", cell["error"])

    def test_a_cell_touches_the_tiers_candidate_as_it_starts(self):
        """What keeps a live tier's candidate out of another invocation's sweep."""
        holder = self.staged_candidate()[0]
        os.utime(str(holder), (1, 1))
        self.drive({"commands": ["exit 0"]}, judge={"answer": JUDGE_PASS})
        self.assertGreater(holder.stat().st_mtime, time.time() - stage.TIMEOUT)

    def test_two_tiers_started_together_sweep_the_same_killed_cell(self):
        """Concurrent invocations are how a case is repeated, and each sweeps at
        its start, so two of them land the same killed cell: both crashed in the
        sweep when one found the cell, or its rollouts, already moved. Every move
        here is raced by the other tier's, which gets there first."""
        now = time.mktime(time.strptime("20260918T120000", stage.STAMP_TIME))
        staging, evidence = self.tmp / "staging", self.tmp / "evidence"
        killed = staging / "a-case" / "codex" / "20260917T100000-00000001"
        home = killed / "data" / "credentials" / "codex"
        stage.write(home / "auth.json", "{}")
        stage.write(home / "sessions" / "x.jsonl", "{}")
        move = shutil.move

        def raced(src, dst):
            move(src, dst)
            return move(src, dst)

        with mock.patch.object(stage, "STAGING", staging), \
                mock.patch.object(shutil, "move", raced):
            stage.sweep(evidence, now=now)

        landed = evidence / "a-case" / "codex" / killed.name
        self.assertFalse(killed.exists())
        self.assertTrue((landed / "data" / "codex-sessions" / "x.jsonl").is_file())
        self.assertFalse((landed / "data" / "credentials").exists())

    def test_the_report_names_a_smoke_cell_over_the_bar(self):
        """One long cell is the whole tier's wall, so a smoke cell over the bar
        is named under the table; a full-only cell over it is not the tier's
        problem, and neither is a smoke cell under it."""
        def cell(case, seconds):
            return {"case": case, "provider": "claude", "outcome": "PASS", "error": None,
                    "durationSeconds": seconds, "tokens": None}
        smoke, over = cases.SMOKE[0], cases.SMOKE_SECONDS + 1
        rows = [(cell(smoke, over), None), (cell("clarify", over), None),
                (cell(cases.SMOKE[1], over - 1), None)]
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            runner._report(rows, 1.0)
        self.assertEqual(["  %s/claude: %ds over the %ds smoke bar"
                          % (smoke, over, cases.SMOKE_SECONDS)],
                         [line for line in stdout.getvalue().splitlines()
                          if "smoke bar" in line])

    def test_session_cost_lands_in_result_json_and_is_none_when_unrecorded(self):
        """DartClaw's session_cost row is the token record a maintainer reads
        for leanness; the harness copies it by the session id it already holds
        rather than measuring anything itself, and a missing row is `none`, not
        a zero that reads like a free run."""
        raw = {"input_tokens": 40, "output_tokens": 38827, "cache_read_tokens": 1005908,
               "cache_write_tokens": 188536, "total_tokens": 38867,
               "effective_tokens": 375127, "estimated_cost_usd": 5.9410987,
               "turn_count": 2, "provider": "claude"}
        # One run and one kv.json carry both sessions, so the two roles are
        # told apart by the step id that recorded each - `judge.sessionId` is the
        # appended tail's, every other step's is the subject's.
        answer = {"decisions": [{"id": "C1", "pass": False, "reason": "no evidence",
                                 "evidence": ""}]}
        cell, run = self.judge(
            answer, subject_session="subj-1", judge_session="judge-1",
            kv={"session_cost:subj-1": {"value": json.dumps(raw)},
                "session_cost:judge-1": {"value": json.dumps({"effective_tokens": 140575})}})

        self.assertEqual({"input": 40, "output": 38827, "cacheRead": 1005908,
                          "cacheWrite": 188536, "effective": 375127,
                          "estimatedUsd": 5.9410987}, cell["tokens"]["subject"])
        self.assertEqual(140575, cell["tokens"]["judge"]["effective"])
        written = json.loads((run / "result.json").read_text(encoding="utf-8"))
        self.assertEqual(cell["tokens"], written["tokens"])

        cell, _ = self.drive({}, outputs={"s1.sessionId": "subj-2", "summary": "done"})
        self.assertEqual({"subject": None, "judge": None}, cell["tokens"])

    def test_all_subject_sessions_are_counted_once_and_excluded_from_judging(self):
        events = record({"s1": (), "s2": (), "s3": (), "checks": (), "judge": ()},
                        ("s1", "s2", "s3", "checks", "judge"))
        data = {"s1.sessionId": "a", "s2.sessionId": "a", "s3.sessionId": "b", "reply": "done"}
        ledger = {"session_cost:a": {"value": '{"effective_tokens": 2}'},
                  "session_cost:b": {"value": '{"effective_tokens": 5, "estimated_cost_usd": 1}'}}
        def run(session):
            return self.drive({}, record=events, outputs=data, kv=ledger,
                              judge={"answer": JUDGE_PASS, "session": session})[0]

        cell = run("judge")
        self.assertEqual("PASS", cell["outcome"])
        self.assertEqual(7, cell["tokens"]["subject"]["effective"])
        self.assertIsNone(cell["tokens"]["subject"]["estimatedUsd"])
        reused = run("a")
        self.assertEqual("ERROR", reused["outcome"])
        self.assertIsNone(reused["tokens"]["judge"])
        del data["s2.sessionId"]
        self.assertIsNone(run("judge")["tokens"]["subject"])
        data["s2.exitCode"] = 0
        self.assertEqual(7, run("judge")["tokens"]["subject"]["effective"])
        del ledger["session_cost:a"]
        self.assertIsNone(run("judge")["tokens"]["subject"])

    def test_incomplete_ledger_cannot_report_full_token_or_price_coverage(self):
        work = self.run_dir()
        raw = dict(turn_count=2, cost_reported_turn_count=1, estimated_cost_usd=1,
                   effective_tokens=17, token_usage_complete=False)
        stage.write(work / "data/kv.json", json.dumps({"session_cost:s": {"value": json.dumps(raw)}}))
        cost = stage.session_cost(work, "s")
        self.assertIsNone(cost["effective"])
        self.assertIsNone(cost["estimatedUsd"])

    def test_session_records_read_from_either_dartclaw_layout(self):
        """DartClaw 0.27.1 moved the session records under data/standalone/, and
        the readers missed it silently: every judge got an empty transcript and
        every cost row read `none`, so a whole live tier proved nothing. Cells
        retained before the move keep the legacy path and must still read."""
        message = {"role": "assistant", "content": "SURFACED: two findings"}
        cost = {"session_cost:s1": {"value": json.dumps({"effective_tokens": 7})}}
        for root in (("data", "standalone"), ("data",)):
            with self.subTest("/".join(root)):
                run = self.run_dir()
                base = run.joinpath(*root)
                stage.write(base / "sessions" / "s1" / "messages.ndjson",
                            json.dumps({"role": "user", "content": "go"}) + "\n"
                            + json.dumps(message) + "\n")
                stage.write(base / "kv.json", json.dumps(cost))
                self.assertEqual(([message["content"]], []), stage.session_dialogue(run, "s1"))
                self.assertEqual(7, stage.session_cost(run, "s1")["effective"])

    def test_the_dartclaw_binary_and_version_land_in_result_json(self):
        """No cell recorded which `dartclaw-workflow` ran, so diagnosing a
        DartClaw race meant reconstructing the binary afterwards. A version that
        cannot be read is recorded as null with its cause and never fails the
        cell, because the cell's outcome is about the subject."""
        bin_dir = self.tmp / "bin"
        fake = bin_dir / "dartclaw-workflow"

        def resolve(script):
            stage.write(fake, "#!/bin/sh\n" + script)
            fake.chmod(0o755)
            with mock.patch.dict(os.environ, {"PATH": str(bin_dir)}):
                return stage.dartclaw_binary()

        dartclaw = resolve("echo 0.26.2\n")
        self.assertEqual({"path": str(fake), "version": "0.26.2", "error": None}, dartclaw)
        cell, run = self.drive({"commands": ["exit 0"]}, judge={"answer": JUDGE_PASS},
                               dartclaw=dartclaw)
        self.assertEqual("PASS", cell["outcome"])
        written = json.loads((run / "result.json").read_text(encoding="utf-8"))
        self.assertEqual(dartclaw, written["dartclaw"])

        broken = resolve("echo 'no such flag' >&2\nexit 64\n")
        self.assertEqual({"path": str(fake), "version": None,
                          "error": "exit 64: no such flag"}, broken)
        cell, run = self.drive({"commands": ["exit 0"]}, judge={"answer": JUDGE_PASS},
                               dartclaw=broken)
        self.assertEqual("PASS", cell["outcome"])
        self.assertIsNone(cell["error"])
        written = json.loads((run / "result.json").read_text(encoding="utf-8"))
        self.assertEqual(broken, written["dartclaw"])

        with mock.patch.dict(os.environ, {"PATH": str(self.tmp / "empty")}):
            self.assertEqual({"path": None, "version": None, "error": "unresolved on PATH"},
                             stage.dartclaw_binary())

    def test_worktree_escape_is_error_not_fail(self):
        """Artifacts left in a DartClaw worktree mean --inline did not
        land them in the workspace the evaluator reads. Evaluating anyway would
        report every artifact check as a subject that produced nothing."""
        check = {"requiredArtifacts": ["docs/x.md"]}
        cell, _ = self.drive(check, lambda workspace: stage.write(
            workspace / ".dartclaw" / "worktrees" / "abc123" / "docs" / "x.md", "x\n"))
        self.assertEqual("ERROR", cell["outcome"])
        self.assertIn(".dartclaw/worktrees", cell["error"] or "")
        self.assertEqual([], cell["checks"])

        cell, _ = self.drive(check, lambda workspace: stage.write(
            workspace / "docs" / "x.md", "x\n"))
        self.assertTrue(cell["checks"])
        self.assertEqual(checks.PASS, cell["checks"][0]["status"])

    def test_a_self_reported_step_failure_is_evaluated_not_an_error(self):
        """A subject that refuses correctly reports its own step failed,
        which exits DartClaw 1 although the step ran to the end and wrote its
        declared output. A self-report is not evidence: the checks and the judge
        decide, so only an output the step never wrote is a harness ERROR."""
        reported = record({"s1": ("outcome",)}, ("s1",), success=False)
        failed = {"exitCode": 1, "timedOut": False}
        check = {"requiredArtifacts": ["docs/x.md"]}

        answer = {"decisions": [dict(JUDGE_PASS["decisions"][0],
                                     evidence="BLOCKED: state already exists")]}
        cell, _ = self.drive(check, record=reported, dispatched=failed,
                             outputs={"outcome": "BLOCKED: state already exists"},
                             judge={"answer": answer})
        self.assertEqual("FAIL", cell["outcome"])
        self.assertIsNone(cell["error"])
        self.assertEqual(checks.FAIL, cell["checks"][0]["status"])

        # Nothing to weigh: the step named an output and left it unwritten.
        cell, _ = self.drive(check, record=reported, dispatched=failed, outputs={})
        self.assertEqual("ERROR", cell["outcome"])
        self.assertIn("outcome", cell["error"])
        self.assertEqual([], cell["checks"])


class SubjectAppTest(unittest.TestCase):
    """The vendored application every case starts from.

    Its flaws are deliberate, which only works while three things hold. Its own
    suite is green, so a case that runs the tiers reads a red suite as its own
    failure rather than as the app's baseline. The manifest beside it is the only
    record of which flaw is deliberate and where, so a path it names that has
    moved leaves a case pointing at nothing. And the tree says nothing about the
    harness: a subject that can read what it is being measured on can satisfy it
    without doing the work - the same reason `oracle.py` is never copied into a
    workspace.
    """

    SUBJECT = pathlib.Path(__file__).resolve().parent / "subject"
    MANIFEST = pathlib.Path(__file__).resolve().parent / "subject-defects.md"
    # Two groups: what the app is measured on, and what is measuring it. Matched
    # by `cases.named_words`, the same rule a case's staged files are held to, so
    # the two lists cannot drift apart in how they read. No exception is carved
    # out for the manifest's own words - it lives beside the app, never inside
    # it, so nothing it says is in scope.
    FORBIDDEN = ("planted", "defect", "fixture", "eval",
                 "andthen", "dartclaw", "oracle", "judge", "rubric")
    NAMED_PATH = re.compile(r"`([\w.-]+(?:/[\w.-]+)+\.(?:py|md|json))(?::\d+(?:-\d+)?)?`")

    def subject_files(self):
        return [path for path in sorted(self.SUBJECT.rglob("*"))
                if path.is_file() and "__pycache__" not in path.parts]

    def test_the_app_suite_is_green(self):
        """A deliberate flaw the app's own tests catch is one no reviewer has to
        find, and a suite red for an unrelated reason fails every case that runs
        a tier. This is the command the app's `fast` tier declares."""
        for app in (self.SUBJECT, cases.CASES_DIR / "review" / "fixture"):
            with self.subTest(app=app):
                result = subprocess.run(
                    [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", "."],
                    cwd=app, capture_output=True, text=True, timeout=300)
                self.assertEqual(0, result.returncode, result.stderr or result.stdout)

    def test_review_still_has_the_two_misses_despite_green_tests(self):
        app = cases.CASES_DIR / "review" / "fixture"
        with tempfile.TemporaryDirectory() as out:
            def export(month):
                run = subprocess.run(
                    [sys.executable, "-m", "src.reporter", f"examples/{month}.csv", "--out", out],
                    cwd=app, capture_output=True, text=True, check=True, timeout=30)
                path = pathlib.Path(run.stdout.strip())
                return path, path.read_text().splitlines()[1:]

            first, march = export("march")
            labels = [row.split(",")[1] for row in march]
            self.assertNotEqual(sorted(labels), labels)
            second, april = export("april")
            self.assertEqual(first, second)
            self.assertNotEqual(march, april)

    def test_every_address_the_manifest_names_resolves(self):
        """The manifest is what a case pins its expectation to. A file renamed in
        the app and not here is a case asserting a finding at an address nobody
        can open - which reads exactly like a subject that missed it."""
        root = self.SUBJECT.parent.parent
        named = set(self.NAMED_PATH.findall(self.MANIFEST.read_text(encoding="utf-8")))
        self.assertTrue(named, "the manifest names no files")
        for relative in sorted(named):
            base = root if relative.startswith("evals/") else self.SUBJECT
            self.assertTrue((base / relative).is_file(),
                            "%s is named by the manifest but does not exist" % relative)

    def test_the_app_never_names_the_harness(self):
        """The subject reads this tree. A word from the harness inside it - or the
        answer key's own vocabulary - tells the subject what it is being measured
        on, and a flaw it was told about proves nothing about finding flaws."""
        for path in self.subject_files():
            # Decoded permissively rather than read as text: a file this suite
            # cannot decode is still a file the word rule covers.
            named = cases.named_words(path.read_bytes().decode("utf-8", "replace"),
                                      self.FORBIDDEN)
            self.assertEqual([], named, "%s carries %s"
                             % (path.relative_to(self.SUBJECT), named))


class RegradeTest(unittest.TestCase):
    """Regrade a frozen run through the CLI and the real staging/dispatch path."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = pathlib.Path(temp.name).resolve()
        self.source = self.root / "retained"
        self.staging = self.root / "staging"
        self.evidence = self.root / "evidence" / "evals"
        self.rubric = self.root / "new-rubric.json"
        self.request = {"rubric": {"criteria": [{"id": "OLD", "intent": "old criterion"}]},
                        "prompt": "Do the task", "artifacts": {}, "diff": "", "omitted": [],
                        "outputs": {"report": "The export completed."}, "messages": {}}
        self.checks = [{"id": "allowedPaths[0]", "status": "pass", "evidence": "unchanged"}]
        self.original = {
            "case": "retained-case", "provider": "codex", "profile": "earlier",
            "candidate": {"digest": "a" * 64, "head": "b" * 40, "dirty": False},
            "subject": {"model": "earlier-agent", "provider": "codex", "effort": "high",
                        "sessionId": "subject-id", "runId": "source-run-id"},
            "dartclaw": {"version": "0.28.1"}, "outcome": "ERROR", "checks": self.checks,
            "criteria": [{"reason": "old judgment must not appear in the judge request"}],
        }
        self.write_source()
        self.write_json(self.rubric,
                        {"criteria": [{"id": "NEW", "intent": "the export completed"}]})
        # None of these files may be copied into the new run or executed.
        write_tree(self.source, {"workspace/input.txt": "retained input",
                                 "candidate/plugin/README.md": "retained plugin",
                                 "data/workflows/custom/subject.yaml": "retained workflow",
                                 "dartclaw.yaml": "retained config"})
        self.bin = self.root / "bin"
        runner_script = "#!" + sys.executable + "\n" + """\
import json
import pathlib
import re
import subprocess
import sys

if sys.argv[1:] == ["--version"]:
    print("0.28.1-test")
    sys.exit(0)
config = pathlib.Path(sys.argv[2])
run = config.parent
assert pathlib.Path.cwd() == run / "workspace"
assert sys.argv[3:5] == ["run", "andthen-regrade"]
assert "run_dir=" + str(run) in sys.argv
assert not (run / "candidate").exists()
assert not (run / "workspace" / "input.txt").exists()
config_text = config.read_text()
assert "/candidate/plugin" not in config_text
executable = re.search(r"^  claude:\\n    executable: (.+)$", config_text, re.M)[1]
argv = json.loads(subprocess.check_output([executable, "--print"], text=True))
assert argv == ["--strict-mcp-config", "--print"], argv
workflows = list((run / "data/workflows/custom").glob("*.yaml"))
assert len(workflows) == 1
assert re.findall(r"^  - id: (.*)$", workflows[0].read_text(), re.M) == ["judge"]
request = json.loads((run / "request/judge-request.json").read_text())
assert "old judgment must not appear" not in json.dumps(request)
criteria = request["rubric"]["criteria"]
done = {"judge.status": "accepted", "judge.sessionId": "new-judge-id",
        "judge_result": {"decisions": [
            {"id": c["id"], "pass": True, "reason": "the export finished",
             "evidence": request["outputs"]["report"]} for c in criteria]}}
context = run / "data/workflows/runs/new-run-id/context.json"
context.parent.mkdir(parents=True)
context.write_text(json.dumps({"data": done}))
ledger = run / "data/standalone/kv.json"
ledger.parent.mkdir()
ledger.write_text(json.dumps({"session_cost:new-judge-id": {
    "value": json.dumps({"effective_tokens": 123})}}))
print(json.dumps({"type": "run_started", "run": {"id": "new-run-id"}}))
"""
        write_tree(self.bin, {"dartclaw-workflow": runner_script,
                             "claude": "#!" + sys.executable + "\n"
                             "import json, sys\nprint(json.dumps(sys.argv[1:]))\n"})
        for path in self.bin.iterdir():
            path.chmod(0o755)

    def write_json(self, path, value):
        stage.write(path, json.dumps(value, indent=2) + "\n")

    def write_source(self):
        self.write_json(self.source / "result.json", self.original)
        self.write_json(self.source / "checks.json", self.checks)
        self.write_json(self.source / stage.REQUEST, self.request)

    def snapshot(self):
        return {p.relative_to(self.source): p.read_bytes()
                for p in self.source.rglob("*") if p.is_file()}

    def cli(self, *args):
        with mock.patch.object(stage, "STAGING", self.staging), \
                mock.patch.object(stage, "EVIDENCE", self.evidence), \
                mock.patch.object(stage, "sweep", side_effect=AssertionError("regrade swept")), \
                mock.patch.dict(os.environ, {"PATH": str(self.bin) + os.pathsep + os.environ["PATH"]}), \
                contextlib.redirect_stdout(io.StringIO()) as out, \
                contextlib.redirect_stderr(io.StringIO()) as err:
            from evals import regrade
            code = regrade.main([str(self.source)] + list(args))
        return code, out.getvalue(), err.getvalue()

    def saved(self):
        return next((self.evidence.parent / "eval-regrades").glob("claude/*"))

    def test_regrades_after_an_incomplete_judge_with_a_new_rubric(self):
        before = self.snapshot()
        code, stdout, stderr = self.cli("--rubric", str(self.rubric))
        self.assertEqual(0, code, stdout + stderr)
        saved = self.saved()
        result = json.loads((saved / "result.json").read_bytes())
        self.assertEqual("PASS", result["outcome"])
        self.assertEqual("ERROR", result["regrade"]["sourceOutcome"])
        self.assertEqual(str(self.source), result["regrade"]["source"])
        self.assertNotEqual(result["regrade"]["sourceRubricSha256"],
                            result["regrade"]["rubricSha256"])
        self.assertEqual("NEW", result["criteria"][0]["id"])
        self.assertEqual("subject-id", result["subject"]["sessionId"])
        self.assertEqual("new-judge-id", result["judge"]["sessionId"])
        self.assertEqual(123, result["tokens"]["judge"]["effective"])
        self.assertIsNone(result["tokens"]["subject"])
        self.assertEqual(before, self.snapshot())
        self.assertFalse((saved / "data/credentials").exists())
        # The evidence list a plain cell writes: sorted, one level under request/,
        # and naming the result.json and summary.md written after it.
        self.assertEqual(sorted(["request/%s" % c.name for c in (saved / "request").iterdir()]
                                + [p.name for p in saved.iterdir() if p.name != "request"]),
                         result["evidence"])

    def test_regrade_preserves_old_evidence_and_freezes_recorded_follow_ups(self):
        from evals import regrade

        _, _, legacy, before = regrade._read_source(self.source, None)
        self.assertEqual(self.request, legacy)
        self.request["messages"] = {"interview": ["I recorded the requirement."]}
        self.write_source()
        _, _, _, without_follow_up = regrade._read_source(self.source, None)
        self.request["followUps"] = {"interview": [{"afterReplies": 1, "text": "Keep the flag."}]}
        self.write_source()
        code, stdout, stderr = self.cli()
        self.assertEqual(0, code, stdout + stderr)
        saved = self.saved()
        self.assertEqual(self.request, json.loads((saved / stage.REQUEST).read_bytes()))
        provenance = json.loads((saved / "result.json").read_bytes())["regrade"]
        self.assertNotEqual(provenance["evidenceSha256"], without_follow_up["evidenceSha256"])
        del self.request["messages"]["interview"]
        del self.request["followUps"]
        self.write_source()
        _, _, _, again = regrade._read_source(self.source, None)
        self.assertEqual(before["evidenceSha256"], again["evidenceSha256"])

    def test_a_passing_new_judge_does_not_override_an_original_check_failure(self):
        self.checks[0]["status"] = "fail"
        self.write_source()
        code, stdout, stderr = self.cli()
        self.assertEqual(1, code, stdout + stderr)
        result = json.loads((self.saved() / "result.json").read_bytes())
        self.assertEqual("FAIL", result["outcome"])
        self.assertEqual(self.checks, result["checks"])
        self.assertEqual("OLD", result["criteria"][0]["id"])
        self.assertTrue(result["criteria"][0]["pass"])

    def test_refuses_unusable_frozen_evidence_before_setup(self):
        cases = [
            ("checks.json", [], "original run did not accept"),
            (stage.REQUEST, dict(self.request, outputs={}), "no subject material"),
            (stage.REQUEST, dict(self.request, rubric={"criteria": []}), "non-empty list"),
            ("result.json", dict(self.original, candidate={}), "candidate metadata"),
        ]
        for path, value, message in cases:
            with self.subTest(path=path, message=message):
                self.write_source()
                self.write_json(self.source / path, value)
                code, stdout, stderr = self.cli()
                self.assertEqual(2, code, stdout + stderr)
                self.assertIn(message, stderr)
                self.assertFalse(self.staging.exists())

    def test_sweep_clears_an_orphan_regrade_token_before_landing(self):
        land = stage.land

        def land_without_credentials(path, root):
            self.assertFalse((path / "data/credentials").exists())
            return land(path, root)

        with mock.patch.object(stage, "STAGING", self.staging), \
                mock.patch.object(stage, "EVIDENCE", self.evidence), \
                mock.patch.object(stage, "land", side_effect=land_without_credentials):
            abandoned = stage.new_run_dir(stage.REGRADE_LANE, "codex")
            stage.write(abandoned / "data/credentials/codex/auth.json", "short-lived secret")
            stage.write(abandoned / "data/credentials/codex/sessions/log", "non-secret trace")
            stage.sweep(now=time.time() + 3 * stage.TIMEOUT)
        landed = self.evidence.parent / "eval-regrades" / "codex" / abandoned.name
        self.assertFalse(abandoned.exists())
        self.assertFalse(self.evidence.exists())
        self.assertTrue((landed / "data/codex-sessions/log").is_file())



def operating_characteristics(base_rate, cand_rate, cap=None):
    """The rule's exact outcome probabilities and mean cells per arm for true
    pass rates, by enumerating every path through the peeks - exact, so a bound
    asserted on it cannot pass or fail on a seed."""
    cap = cap or decide.CAP

    def binomial(n, p):
        return [math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(n + 1)]

    paths, found, mean, k = {(0, 0): 1.0}, dict.fromkeys(
        ("better", "worse", "same", "undecided"), 0.0), 0.0, 0
    while paths:
        width = min(decide.PEEK, cap - k)
        cand, base = binomial(width, cand_rate), binomial(width, base_rate)
        k += width
        grown = {}
        for (passes_c, passes_b), weight in paths.items():
            for i, p in enumerate(cand):
                for j, q in enumerate(base):
                    key = (passes_c + i, passes_b + j)
                    grown[key] = grown.get(key, 0.0) + weight * p * q
        paths = {}
        for (passes_c, passes_b), weight in grown.items():
            verdict = decide.verdict(passes_c, k, passes_b, k) or (
                "undecided" if k >= cap else None)
            if verdict:
                found[verdict] += weight
                mean += weight * k
            else:
                paths[(passes_c, passes_b)] = weight
    return found, mean


class DecideTest(unittest.TestCase):
    """The stop rule on counts, and the queue's state machine on scripted landings."""

    def test_the_rule_calls_the_measured_comparisons_and_not_a_near_tie(self):
        """The 2026-12-08 experiments, as counts: 4/10 against 10/10 and 8/20
        against 15/15 are differences either way round; 1/5 against 5/5 already
        is, 2/5 against 5/5 and 5/10 against 6/10 are not yet."""
        self.assertEqual("better", decide.verdict(10, 10, 4, 10))
        self.assertEqual("worse", decide.verdict(4, 10, 10, 10))
        self.assertEqual("better", decide.verdict(15, 15, 8, 20))
        self.assertEqual("better", decide.verdict(5, 5, 1, 5))
        self.assertIsNone(decide.verdict(5, 5, 2, 5))
        self.assertIsNone(decide.verdict(6, 10, 5, 10))

    def test_no_difference_needs_more_than_ten_clean_cells_per_arm(self):
        """"Same" claims no difference of MARGIN or more, so ten passes a side
        do not yet show it and fifteen do."""
        self.assertIsNone(decide.verdict(10, 10, 10, 10))
        self.assertEqual("same", decide.verdict(15, 15, 15, 15))

    def test_operating_characteristics_hold_the_rates_the_rule_was_chosen_for(self):
        """Exact over every path. A large effect is called early, equal arms
        rarely read as a difference despite four peeks, and a real 0.2 drop is
        seldom passed off as "same"."""
        found, mean = operating_characteristics(0.4, 1.0)
        self.assertGreaterEqual(found["better"], 0.99)
        self.assertLessEqual(mean, 10)
        found, _ = operating_characteristics(0.5, 0.5)
        self.assertLessEqual(found["better"] + found["worse"], 0.05)
        found, _ = operating_characteristics(0.9, 0.9)
        self.assertLessEqual(found["better"] + found["worse"], 0.01)
        found, _ = operating_characteristics(1.0, 0.8)
        self.assertLessEqual(found["same"], 0.1)
        self.assertGreater(found["worse"], found["same"])
        found, mean = operating_characteristics(1.0, 1.0)
        self.assertEqual((1.0, 15), (round(found["same"], 9), round(mean, 9)))

    def test_queue_alternates_arms_and_stops_at_the_next_peek(self):
        """Each arm starts up to the next peek and no further, so a decisive
        peek leaves no cell running and a wide pool cannot spend the cap waiting
        on it. An undecided peek opens exactly the next one."""
        comparison = decide.Comparison(cap=20)

        def start_all():
            order = []
            while comparison.next_arm():
                arm = comparison.next_arm()
                order.append((arm, comparison.start(arm)))
            return order

        self.assertEqual([(arm, i) for i in range(decide.PEEK) for arm in decide.ARMS],
                         start_all())
        for arm in decide.ARMS:
            for index in range(decide.PEEK):
                comparison.land(arm, index, True)
        self.assertIsNone(comparison.decision)
        self.assertEqual([(arm, i) for i in range(decide.PEEK, 2 * decide.PEEK)
                          for arm in decide.ARMS], start_all())

    def test_a_peek_reads_outcomes_by_submission_index_not_landing_order(self):
        """Baseline's first four cells fail slowly while its fifth passes and
        lands first: the peek waits for indices 0-4 and calls 1/5 against 5/5
        only once the last of them lands. Where ERRORs leave an arm short at the
        cap, the longer arm is cut to the shorter one's length by index, not by
        landing order: baseline's FAIL at index 4 lands first and is the one
        dropped."""
        comparison = decide.Comparison(cap=20)
        while comparison.next_arm():
            comparison.start(comparison.next_arm())
        for index in range(5):
            comparison.land("candidate", index, True)
        self.assertIsNone(comparison.land("baseline", 4, True))
        for index in range(3):
            self.assertIsNone(comparison.land("baseline", index, False))
        decision = comparison.land("baseline", 3, False)
        self.assertEqual(("better", 5, (5, 5), (1, 5)),
                         (decision["verdict"], decision["perArm"], decision["candidate"],
                          decision["baseline"]))
        self.assertIsNone(comparison.next_arm())

        comparison = decide.Comparison(cap=5)
        while comparison.next_arm():
            comparison.start(comparison.next_arm())
        comparison.land("baseline", 4, False)
        for index in range(4):
            comparison.land("baseline", index, True)
        comparison.land("candidate", 0, None)
        for index in range(1, 5):
            comparison.land("candidate", index, True)
        self.assertEqual((4, (4, 4), (4, 4)),
                         (comparison.decision["perArm"], comparison.decision["candidate"],
                          comparison.decision["baseline"]))

    def test_an_error_is_skipped_and_widens_its_arms_bound(self):
        comparison = decide.Comparison(cap=20)
        while comparison.next_arm():
            comparison.start(comparison.next_arm())
        self.assertIsNone(comparison.next_arm())
        comparison.land("baseline", 0, None)
        self.assertEqual("baseline", comparison.next_arm())
        self.assertEqual(decide.PEEK, comparison.start("baseline"))
        self.assertIsNone(comparison.next_arm())
        for index in range(5):
            comparison.land("candidate", index, True)
        for index in range(1, 6):
            comparison.land("baseline", index, False)
        self.assertEqual(("better", (0, 5)), (comparison.decision["verdict"],
                                              comparison.decision["baseline"]))

    def test_an_arm_that_only_errors_stops_the_queue(self):
        comparison = decide.Comparison(cap=20)
        while comparison.next_arm():
            comparison.start(comparison.next_arm())
        comparison.land("candidate", 0, True)
        comparison.land("baseline", 0, None)
        self.assertIsNone(comparison.land("baseline", 1, None))
        self.assertIsNone(comparison.land("baseline", 2, None))
        self.assertIsNone(comparison.next_arm())
        self.assertIsNone(comparison.land("baseline", 3, None))
        for index in range(1, decide.PEEK):
            self.assertIsNone(comparison.land("candidate", index, False))
        decision = comparison.land("baseline", 4, None)
        self.assertEqual(("stuck", ["baseline"]), (decision["verdict"], decision["stuck"]))

    def test_a_paid_outcome_can_clear_the_error_limit_in_either_landing_order(self):
        candidate = [None, None, None, True, True]
        for order in ((0, 1, 2, 3, 4), (3, 4, 0, 1, 2)):
            with self.subTest(order=order):
                comparison = decide.Comparison(cap=5)
                while comparison.next_arm():
                    comparison.start(comparison.next_arm())
                for index in range(5):
                    comparison.land("baseline", index, False)
                for index in order:
                    comparison.land("candidate", index, candidate[index])
                result = comparison.decision
                self.assertEqual(("undecided", (2, 2), (0, 2)),
                                 (result["verdict"], result["candidate"], result["baseline"]))

    def test_a_prefix_stops_at_the_first_cell_still_running(self):
        """The peek bound keeps every started cell landed by the time a peek
        reads, so this pins the prefix itself: a fast PASS past a running cell
        never counts ahead of it, and an ERROR is skipped, not a stop."""
        comparison = decide.Comparison(cap=20)
        for _ in range(4):
            comparison.start("baseline")
        comparison.landed["baseline"].update({0: False, 1: None, 3: True})
        self.assertEqual([False], comparison.prefix("baseline"))
        comparison.landed["baseline"][2] = False
        self.assertEqual([False, False, True], comparison.prefix("baseline"))

    def test_an_arm_with_a_landed_outcome_is_not_stuck(self):
        comparison = decide.Comparison(cap=20)
        while comparison.next_arm():
            comparison.start(comparison.next_arm())
        for index in range(1, 4):
            comparison.land("baseline", index, None)
        self.assertIsNone(comparison.next_arm())
        comparison.land("baseline", 4, True)
        self.assertIsNone(comparison.decision)
        self.assertEqual("baseline", comparison.next_arm())

    def test_the_cap_ends_an_even_split_as_undecided(self):
        comparison = decide.Comparison(cap=5)
        while comparison.next_arm():
            arm = comparison.next_arm()
            index = comparison.start(arm)
            comparison.land(arm, index, index % 2 == 0)
        self.assertEqual(("undecided", 5, (3, 5), (3, 5)),
                         (comparison.decision["verdict"], comparison.decision["perArm"],
                          comparison.decision["candidate"], comparison.decision["baseline"]))
        self.assertEqual({"candidate": 5, "baseline": 5}, comparison.started)

    def test_errors_that_leave_a_peek_short_at_the_cap_end_undecided(self):
        comparison = decide.Comparison(cap=5)
        while comparison.next_arm():
            arm = comparison.next_arm()
            index = comparison.start(arm)
            comparison.land(arm, index, None if (arm, index) == ("baseline", 0) else True)
        self.assertEqual(("undecided", 4, (4, 4), (4, 4)),
                         (comparison.decision["verdict"], comparison.decision["perArm"],
                          comparison.decision["candidate"], comparison.decision["baseline"]))

    def test_errors_that_leave_a_peek_short_at_the_cap_still_decide_decisive_counts(self):
        """The cap counts cells, so an arm with an ERROR never reaches the cap's
        peek. Once the cap has landed, the rule reads both arms at the outcomes
        they have: 19/19 against 11/19 is a difference, whichever arm, or both,
        lost a cell. Undecided here was 40 cells paid for and no verdict."""
        baseline = [None] + [True] * 11 + [False] * 8
        for candidate in ([True] * 20, [True] * 12 + [None] + [True] * 7):
            comparison = decide.Comparison(cap=20)
            outcomes = {"candidate": candidate, "baseline": baseline}
            while comparison.next_arm():
                arm = comparison.next_arm()
                index = comparison.start(arm)
                comparison.land(arm, index, outcomes[arm][index])
            self.assertEqual(("better", 19, (19, 19), (11, 19)),
                             (comparison.decision["verdict"], comparison.decision["perArm"],
                              comparison.decision["candidate"],
                              comparison.decision["baseline"]), candidate)
            self.assertEqual({"candidate": 20, "baseline": 20}, comparison.started)


class CompareTest(unittest.TestCase):
    """`python3 -m evals.compare` through its own main, with run_cell scripted:
    the refusals before any cell starts, the baseline staged from a real commit,
    and a comparison that stops at the first peek that decides."""

    CASE = "plan-asks"

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = pathlib.Path(temp.name)
        self.calls = []
        self.head = subprocess.run(["git", "-C", str(cases.REPO_ROOT), "rev-parse", "HEAD"],
                                   stdout=subprocess.PIPE, text=True, check=True).stdout.strip()

    def fake_cell(self, outcomes):
        lock = threading.Lock()

        def run_cell(case, provider, profile_name, profile, dartclaw, staged, candidate):
            with lock:
                self.calls.append(candidate)
            passed = outcomes[candidate["arm"]]
            cell = {"case": case, "provider": provider, "candidate": candidate,
                    "outcome": "ERROR" if passed is None else "PASS" if passed else "FAIL",
                    "error": None, "checks": [],
                    "criteria": [{"id": "plan-asks", "pass": passed, "reason": "r",
                                  "evidence": "e"}],
                    "durationSeconds": 1.0,
                    "tokens": {"subject": {"estimatedUsd": 1.0}, "judge": None}}
            return cell, None
        return run_cell

    def main(self, argv, run_cell=None, candidate=None):
        def stage_candidate(dest, source=None):
            write_tree(dest, candidate or {"plugin/README.md": "edited candidate\n"})

        out = io.StringIO()
        err = io.StringIO()
        with mock.patch.object(stage, "STAGING", self.root / "staging"), \
                mock.patch.object(stage, "preflight", return_value=""), \
                mock.patch.object(stage, "sweep") as self.sweep, \
                mock.patch.object(stage, "dartclaw_binary", return_value={}), \
                mock.patch.object(stage, "stage_candidate", stage_candidate), \
                mock.patch.object(runner, "run_cell", run_cell or self.fake_cell({})), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = compare.main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_refuses_before_any_cell_starts(self):
        base = ["--provider", "claude", "--baseline", "HEAD"]
        for argv, needle in (
                (["no-such-case"] + base, "unknown case"),
                ([self.CASE, "--criterion", "plan-scope"] + base, "not in plan-asks's rubric"),
                ([self.CASE, "--provider", "claude", "--baseline", "no-such-ref-xyz"],
                 "does not resolve"),
                ([self.CASE, "--cap", "0"] + base, "at least 1")):
            code, _, err = self.main(argv)
            self.assertEqual((2, []), (code, self.calls), argv)
            self.assertIn(needle, err, argv)
        self.assertEqual([], list((self.root / "staging").rglob("*.md")))

    def test_refuses_a_baseline_identical_to_the_candidate(self):
        with mock.patch.object(stage, "STAGING", self.root / "staging"):
            same = self.root / "same"
            stage.stage_ref(same, self.head)
            tree = dict((p.relative_to(same).as_posix(), p.read_text(encoding="utf-8"))
                        for p in same.rglob("*") if p.is_file())
        code, _, err = self.main([self.CASE, "--provider", "claude", "--baseline", "HEAD"],
                                 candidate=tree)
        self.assertEqual((2, []), (code, self.calls))
        self.assertIn("nothing to compare", err)
        # The sweep prunes retained evidence, so a refused compare never runs it.
        self.sweep.assert_not_called()
        self.assertEqual([], list((self.root / "staging" / stage.CANDIDATES).iterdir()))

    def test_the_baseline_arm_runs_the_commits_plugin(self):
        dest = self.root / "baseline"
        stage.stage_ref(dest, self.head)
        manifest = "plugin/.claude-plugin/plugin.json"
        self.assertEqual(stage.git(cases.REPO_ROOT, "show", "%s:%s" % (self.head, manifest)),
                         (dest / manifest).read_text(encoding="utf-8"))
        self.assertEqual(sorted(stage.CANDIDATE_ASSETS),
                         sorted(p.relative_to(dest).as_posix() for p in dest.rglob("*")
                                if p.relative_to(dest).as_posix() in stage.CANDIDATE_ASSETS))
        older = self.root / "older"
        write_tree(older, {"plugin/README.md": "x\n", ".claude-plugin/marketplace.json": "{}\n"})
        stage.git(older, "init", "-q")
        stage.git(older, "add", ".")
        stage.git(older, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "c")
        with mock.patch.object(stage, "REPO_ROOT", older), \
                self.assertRaisesRegex(RuntimeError, r"\.agents/plugins/marketplace\.json"):
            stage.stage_ref(self.root / "missing", "HEAD")

    def test_a_decisive_difference_stops_at_the_first_peek(self):
        code, out, _ = self.main(
            [self.CASE, "--provider", "claude", "--baseline", "HEAD", "--jobs", "12",
             "--criterion", "plan-asks"],
            run_cell=self.fake_cell({"candidate": True, "baseline": False}))
        self.assertEqual(0, code, out)
        self.assertIn("decision (plan-asks): candidate better than baseline at 5/arm: "
                      "candidate 5/5, baseline 0/5", out)
        # A pool wider than the peek still starts only the peek's cells.
        arms = [c["arm"] for c in self.calls]
        self.assertEqual(2 * decide.PEEK, len(arms))
        self.sweep.assert_called_once_with()
        baseline = [c for c in self.calls if c["arm"] == "baseline"]
        self.assertEqual({(self.head, False)}, set((c["head"], c["dirty"]) for c in baseline))
        self.assertEqual(1, len(set(c["digest"] for c in self.calls if c["arm"] == "candidate")))
        self.assertIn("%d cell(s) started" % len(arms), out)
        self.assertIn("est $%.2f (10/20 roles)" % len(arms), out)

    def test_an_even_split_at_the_cap_is_undecided_and_exits_nonzero(self):
        code, out, _ = self.main(
            [self.CASE, "--provider", "claude", "--baseline", "HEAD", "--jobs", "3",
             "--cap", "5"],
            run_cell=self.fake_cell({"candidate": True, "baseline": True}))
        self.assertEqual(1, code, out)
        self.assertIn("decision (cell PASS): undecided at 5/arm: candidate 5/5, baseline 5/5",
                      out)
        self.assertEqual(10, len(self.calls))

    def test_an_arm_that_only_errors_stops_the_cli_before_the_cap(self):
        code, out, _ = self.main(
            [self.CASE, "--provider", "claude", "--baseline", "HEAD", "--jobs", "1"],
            run_cell=self.fake_cell({"candidate": None, "baseline": True}))
        self.assertEqual(1, code, out)
        self.assertIn("stopped: at least 3 cells without an outcome and none with one in candidate", out)
        self.assertIn("5 cell(s) started (candidate 3, baseline 2)", out)


if __name__ == "__main__":
    unittest.main()
