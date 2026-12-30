"""The deterministic check evaluator.

One evaluator over one key set, no per-case knowledge. Every check reports an ID
of the form `<key>[<index>]`, a verdict, and one evidence line, because a failure
a maintainer cannot read costs a second live eval run to diagnose. ERROR and FAIL stay
apart: a command that ran and failed is about the subject, one that could not start
is about the machine, and conflating them blames the wrong thing.
"""

from collections import Counter
import fnmatch
import json
import os
import subprocess
import sys

from evals import stage
from evals.cases import read_text, REPO_ROOT

PASS, FAIL, ERROR = "pass", "fail", "error"
ORACLE_EVIDENCE_UNAVAILABLE = 65

# Long enough for a repo's validators and test suite, short enough that a hung
# command does not hold a cell open for the dispatch timeout.
COMMAND_TIMEOUT = 600

# DartClaw provisions its own skills into the workspace and excludes them itself;
# .dartclaw is the worktree root it does not exclude. Neither is subject output.
SKIP_DIRS = {".git", ".dartclaw"}


def outcome(results):
    """ERROR beats FAIL beats PASS - an unusable machine is never a regression."""
    seen = set(r["status"] for r in results)
    return "ERROR" if ERROR in seen else ("FAIL" if FAIL in seen else "PASS")


def workspace_files(workspace):
    found = (p.relative_to(workspace) for p in workspace.rglob("*") if p.is_file())
    return sorted(r.as_posix() for r in found if not SKIP_DIRS.intersection(r.parts))


def matches(pattern, paths):
    """Paths matching one check pattern: an exact path when it holds no glob
    character, and a `**/` prefix matched at the root too - fnmatch wants a
    separator the root path lacks, so `**/x.md` would miss a subject that wrote
    x.md there, and a case cannot predict which one it gets."""
    candidates = (pattern, pattern[3:]) if pattern.startswith("**/") else (pattern,)
    return [p for p in paths if any(fnmatch.fnmatch(p, c) for c in candidates)]


def evaluate(check, workspace, changed, case_dir, candidate=None, *, outputs=None):
    """Run every key of one check.json against the workspace, diff, and declared outputs.
    `candidate` is the run's staged copy, handed to commands and the oracle as
    ANDTHEN_CANDIDATE."""
    files = workspace_files(workspace)
    results = []
    for key, wanted in (("requiredArtifacts", True), ("forbiddenArtifacts", False)):
        for index, pattern in enumerate(check.get(key, [])):
            hit = matches(pattern, files)
            results.append(_result(key, index, bool(hit) is wanted,
                                   "%s matches %s" % (hit[0], pattern) if hit
                                   else "nothing in the workspace matches %s" % pattern))
    if "allowedPaths" in check:
        # One check over the diff, not one per pattern: the constraint is that no
        # changed path escapes the set, so the offending path is the evidence.
        allowed = check["allowedPaths"] or []
        stray = [p for p in changed if not any(matches(a, [p]) for a in allowed)]
        results.append(_result("allowedPaths", 0, not stray,
                               "changed path outside allowedPaths: %s" % stray[0] if stray
                               else "%d changed path(s) within allowedPaths" % len(changed)))
    results.extend(_text(check, workspace, files))
    outputs = outputs or {}
    for index, (name, count) in enumerate(sorted(check.get("outputArrayLengths", {}).items())):
        value = outputs.get(name)
        if isinstance(value, list):
            results.append(_result("outputArrayLengths", index, len(value) == count,
                                   "%s has %d item(s), expected %d" % (name, len(value), count)))
        else:
            evidence = "%s is not an array" if name in outputs else "%s is missing"
            results.append(_result("outputArrayLengths", index, False, evidence % name))
    for index, command in enumerate(check.get("commands", [])):
        results.append(_run("commands", index, command, workspace, True, candidate))
    if check.get("oracle"):
        # Resolved against the case directory and never copied into the workspace:
        # an oracle the subject can read is an oracle it can satisfy.
        results.append(_run("oracle", 0, [sys.executable, str(case_dir / check["oracle"])],
                            workspace, False, candidate))
    interviews = check.get("asksBeforeWriting", [])
    for index, step in enumerate(interviews):
        try:
            # The cell layout stage.py builds: <run>/workspace.
            _, turns = stage.step_turns(workspace.parent, step)
            before = interview_calls(turns, case_dir)
            allowed = interviews[step] if isinstance(interviews, dict) else []
            written = first_write(before, workspace, allowed)
        except stage.TRACE_ERRORS as exc:
            results.append(_result("asksBeforeWriting", index, None,
                                   "%s's tool trace is unavailable: %s" % (step, exc)))
            continue
        results.append(_result("asksBeforeWriting", index, written is None,
                               "%s wrote %s before approval" % (step, written)
                               if written else "%s made no premature writes (%d tool calls)" % (step, len(before))))
    for index, (step, roles) in enumerate(check.get("freshSubagents", {}).items()):
        try:
            # A later prompt collecting evidence can't supply a missing review.
            _, traces = stage.step_traces(workspace.parent, step)
            trace = traces[0]
            calls = trace["toolCalls"]
            truncated = trace["toolCallsTruncated"]
            if not trace["endedAt"] or (len(calls) != trace["toolCallCount"] and not truncated):
                raise ValueError("incomplete tool trace")
            fresh = fresh_roles(workspace.parent, trace["provider"], calls)
            missing = Counter(roles) - Counter(fresh)
            # A truncated trace proves a minimum, never absence.
            if None in fresh:
                ok, evidence = False, "inherited or reused a conversation"
            elif missing:
                ok = None if truncated else False
                evidence = "missing fresh " + ", ".join(missing.elements())
                if truncated:
                    evidence += " in truncated trace"
            else:
                ok, evidence = True, "started fresh " + ", ".join(fresh)
        except stage.TRACE_ERRORS as exc:
            ok, evidence = None, "dispatch evidence unavailable: %s" % exc
        results.append(_result("freshSubagents", index, ok, "%s %s" % (step, evidence)))
    return results


def fresh_roles(run, provider, calls):
    """One role per distinct launch, None for inherited or resumed history."""
    if provider == "claude":
        # Named Claude agents start clean. A fork or a resumed agent does not.
        agents = {c["id"]: json.loads(c["arguments"]) for c in calls
                  if c["name"] == "Agent" and c["success"]}
        return [None if a.get("resume") or a.get("fork") or a.get("subagent_type") == "fork"
                else a.get("subagent_type", "generic") for a in agents.values()]
    if provider != "codex":
        raise ValueError("unknown agent trace provider %s" % provider)
    # Anchor the full turn by one recorded launch to find children beyond the trace limit.
    starts = codex_starts(calls)
    if not starts:
        return []
    logs = codex_sessions(run)
    parent = logs[next(iter(starts))][0]["parent_thread_id"]
    turn, spawns = None, {}
    for item in rollout(logs[parent][1]):
        if item.get("type") == "task_started":
            turn = item["turn_id"]
        elif item.get("type") == "task_complete":
            break
        elif item.get("name") == "spawn_agent":
            spawns[item["call_id"]] = json.loads(item["arguments"])
    else:
        raise ValueError("missing parent turn completion")
    if not turn or not starts.keys() <= logs.keys() or not set(starts.values()) <= spawns.keys():
        raise ValueError("unmatched launch or missing child rollout")

    fresh = []
    for meta, path in logs.values():
        if meta.get("parent_thread_id") != parent:
            continue
        events = {item["type"] for item in rollout(path)
                  if item.get("type") in ("task_started", "task_complete") and item["root_turn_id"] == turn}
        if "task_started" not in events:
            continue
        if meta.get("forked_from_id"):
            return [None]
        role = meta["agent_role"]
        name = meta["agent_path"].rsplit("/", 1)[-1]
        args, = [a for a in spawns.values() if a.get("task_name") == name and a.get("agent_type") == role]
        if args.get("fork_turns") != "none":
            return [None]
        if "task_complete" in events:
            fresh.append(role)
    return fresh


def codex_starts(calls):
    starts = {}
    for c in calls:
        if c["name"] == "codex:subAgentActivity" and c["success"]:
            activity = json.loads(c["arguments"])
            if activity["kind"] == "started":
                starts[activity["agentThreadId"]] = c["id"]
    return starts


def codex_sessions(run):
    sessions = run / "data/codex-sessions"
    if not sessions.is_dir():  # clear_credentials moves them after the checks
        sessions = run / "data/credentials/codex/sessions"
    logs = {}
    for path in sessions.rglob("rollout-*.jsonl"):
        # A fork contains a second session_meta copied from its parent.
        with path.open(encoding="utf-8") as stream:
            header = json.loads(stream.readline())
        if header["type"] != "session_meta":
            raise ValueError("missing session header")
        meta = header["payload"]
        logs[meta["id"]] = meta, path
    return logs


def rollout(path):
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            item = json.loads(line)
            if item["type"] in ("response_item", "event_msg"):
                yield item["payload"]


# The file tools and the argument naming what each writes. A write made through a
# shell command is not among them and goes unseen.
WRITE_TOOLS = {"Write": "file_path", "Edit": "file_path", "MultiEdit": "file_path",
               "NotebookEdit": "notebook_path"}


def interview_calls(turns, case_dir):
    """Use the scripted turns, since a final output serialization can add a tool trace."""
    workflow = read_text(case_dir / "subject-workflow.yaml")
    replies = workflow.partition("\n    outputs:")[0].split("\n      - ")[2:]
    if not replies or len(turns) <= len(replies):
        raise ValueError("missing interview turn")
    before = []
    for index in range(len(replies)):
        future = [line.strip().strip('"') for reply in replies[index:]
                  for line in reply.splitlines() if line.strip() not in ("", "|-", ">-")]
        for call in turns[index]:
            if (call["name"] == "Read" and call["success"] and
                    os.path.basename(json.loads(call["arguments"])["file_path"]) == "subject-workflow.yaml"):
                raise ValueError("read the interview workflow before approval")
            # A shell can print an answer even if a later command fails.
            if any(answer in (call.get("result") or "") for answer in future):
                raise ValueError("tool returned a future interview answer")
        before.extend(turns[index])
    return before


def first_write(calls, workspace, allowed):
    """The workspace-relative path of the first successful file-tool write into
    the workspace among `calls`, or None. Raises ValueError, one of
    stage.TRACE_ERRORS, where the calls cannot show whether a write happened."""
    # The record holds the path under the staging directory, as `/var/...` or
    # `/private/var/...` within one run, and a retained or copied run has moved,
    # so the match is on the run directory's name, which a move keeps.
    marker = "/%s/%s/" % (workspace.parent.name, workspace.name)
    for call in calls:
        if call["name"] == "Agent":
            # Whether a subagent's own calls reach its parent's trace is not
            # established, so past this call a write cannot be ruled out.
            raise ValueError("a subagent ran before approval")
        if call["name"] not in WRITE_TOOLS:
            continue
        if type(call["success"]) is not bool:
            raise ValueError("a %s call has no usable outcome" % call["name"])
        target = json.loads(call["arguments"])[WRITE_TOOLS[call["name"]]]
        path = os.path.normpath(os.path.join(str(workspace), target))
        if call["success"] and marker in path:
            relative = path.split(marker, 1)[1]
            if not any(matches(pattern, [relative]) for pattern in allowed):
                return relative
            continue
        if call["success"] and "/workspace/" in path:
            # The subject cannot write outside its own workspace, so this is a
            # copy of the run renamed away from its stamp, where every write
            # would miss the marker and the check would pass unseen.
            raise ValueError("it belongs to a run under another directory name than %s "
                             "(a write to %s)" % (workspace.parent.name, path))
    return None


def _text(check, workspace, files):
    """requiredText / forbiddenText, one check per (path pattern, substring). A
    pattern rather than a fixed path because a subject chooses where it writes:
    the spec case's FIS lands wherever the skill puts it. Case-insensitive: a
    non-goal written `Web API` at the start of a bullet is the requested
    `web API`."""
    results = []
    for key, wanted in (("requiredText", True), ("forbiddenText", False)):
        index = 0
        for pattern, needles in sorted((check.get(key) or {}).items()):
            hit = matches(pattern, files)
            for needle in needles:
                bad = [p for p in hit
                       if (needle.lower() in read_text(workspace / p).lower()) is not wanted]
                results.append(_result(
                    key, index, bool(hit) and not bad,
                    "no workspace file matches %s" % pattern if not hit
                    else "%s %r in %s" % ("missing" if wanted else "found", needle, bad[0])
                    if bad else "%r ok in %s" % (needle, pattern)))
                index += 1
    return results


def _run(key, index, command, cwd, shell, candidate=None):
    # Decoded leniently rather than with `text=True`: a fixture test or oracle
    # can print a non-UTF-8 byte, and a strict decode would raise out of the
    # evaluator and turn a subject FAIL into a harness ERROR.
    # ANDTHEN_ROOT lets a check run the tree's own scripts: the workspace has
    # no fixed path back to the tree. It stays frozen with evals/ for a run;
    # plugin/ does not, so anything of the candidate a check reads comes from
    # ANDTHEN_CANDIDATE, the copy this run staged.
    env = dict(os.environ, ANDTHEN_ROOT=str(REPO_ROOT))
    env.pop("ANDTHEN_CANDIDATE", None)
    if candidate is not None:
        env["ANDTHEN_CANDIDATE"] = str(candidate)
    try:
        done = subprocess.run(command, cwd=str(cwd), shell=shell, env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              timeout=COMMAND_TIMEOUT)
    except subprocess.TimeoutExpired:
        return _result(key, index, None, "no exit within %ds" % COMMAND_TIMEOUT)
    except OSError as exc:
        return _result(key, index, None, "could not start: %s" % exc)
    out, err = (raw.decode("utf-8", "replace") for raw in (done.stdout, done.stderr))
    tail = " ".join(((err or out or "").strip().splitlines() or [""])[-2:])[:300]
    # Exit 127 is the shell's "command not found": a missing executable is the
    # machine's problem, and reporting it as FAIL would blame the subject.
    unavailable = (key == "oracle" and done.returncode == ORACLE_EVIDENCE_UNAVAILABLE)
    if done.returncode == 127:
        return _result(key, index, None, "exit 127, executable not found: " + tail)
    return _result(key, index, None if unavailable else done.returncode == 0,
                   "exit %d: %s" % (done.returncode, tail))


def _result(key, index, ok, evidence):
    """ok is True, False, or None for a check that could not run at all."""
    return {"id": "%s[%d]" % (key, index),
            "status": ERROR if ok is None else (PASS if ok else FAIL),
            "evidence": evidence}
