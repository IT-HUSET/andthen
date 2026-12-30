"""python3 -m evals.run <case|smoke|full>... --provider claude|codex|both [--jobs N]

After selection and preflight a cell stages, dispatches once and records the result.
Every cell that did not pass then runs RERUNS more times on the same candidate, and
two passes of three clear it: subject and judge are both sampled, so one red says
little, and a suite of this many cells would almost never be green on one try. The
runner carries no per-case knowledge - everything specific to a case lives in its
directory, which makes growing the corpus a data change. The checks and the
judge are steps of that same run, appended from workflows/tail.yaml,
so the runner reads their results out of the run it already dispatched rather than
assembling and dispatching a second one. Both weigh every cell: a PASS is the
checks and the judge's criteria together, so neither layer can veto the other and
a failing check is read beside a verdict rather than in place of one. The
outcomes are not grades of each other: FAIL is about the subject, ERROR about the
case, the machine, or the judge and never a regression, PASS one run's evidence.
A refused selection leaves previous evidence intact.

A tier is a named set (cases.SMOKE, or every case), and --jobs runs its cells N
at a time: each cell is its own DartClaw run over its own run directory and
workspace, so no cell can see another's work and the only limit is what the
provider subscriptions will serve at once. Wall time is what makes a suite get
run at all - one cell at a time makes the full tier hours.
"""

import argparse
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

from evals import cases, checks, stage

RERUNS = 2
# More reds than this is a broken candidate or machine, and reruns would only pay
# for the same news twice.
RECOVERY_LIMIT = 6


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python3 -m evals.run")
    parser.add_argument("case", nargs="+", help="case directory names or tiers (%s)"
                        % ", ".join(cases.TIERS))
    parser.add_argument("--provider", required=True)
    parser.add_argument("--jobs", type=int, default=1, help="cells run at a time")
    args = parser.parse_args(argv)
    chosen = args.provider

    discovered = cases.discover()
    unknown = [w for w in args.case if w not in cases.TIERS and w not in discovered]
    if unknown:
        return _refuse("unknown case %r; tiers: %s; discovered under %s: %s"
                       % (unknown[0], ", ".join(cases.TIERS), cases.CASES_DIR.name,
                          ", ".join(discovered) or "none"))
    if chosen not in cases.PROVIDER_CHOICES:
        return _refuse("unknown provider %r; valid: %s"
                       % (chosen, ", ".join(cases.PROVIDER_CHOICES)))
    if args.jobs < 1:
        return _refuse("--jobs must be at least 1")
    providers = list(cases.PROVIDERS) if chosen == "both" else [chosen]
    try:
        profile = stage.ready_profile(providers)
    except ValueError as exc:
        return _refuse(str(exc))

    selected = []
    for provider in providers:
        for wanted in args.case:
            for name in (cases.tier(wanted, provider) if wanted in cases.TIERS else [wanted]):
                if (name, provider) not in selected:
                    selected.append((name, provider))
    for name in dict.fromkeys(name for name, _ in selected):
        invalid = cases.validate(cases.CASES_DIR / name)
        if invalid:
            return _refuse("%s: %s" % (name, "; ".join(invalid)))
    started = time.time()
    queue = selected
    if args.jobs > 1 and all(wanted in cases.TIERS for wanted in args.case):
        key = stage.profile_id(profile)
        estimates = {cell: stage.duration_estimate(*cell, key) for cell in selected}
        observed = [seconds for seconds in estimates.values() if seconds]
        typical = statistics.median(observed) if observed else 0
        for cell, seconds in estimates.items():
            if not seconds:
                estimates[cell] = float("inf") if cell[0] in cases.LONG_CASES else typical
        queue = sorted(selected, key=estimates.get, reverse=True)
    stage.sweep()
    dartclaw = stage.dartclaw_binary()
    # Staged once, before the pool: every cell runs these bytes, and plugin/ is
    # editable from here on. The cells' own copies outlive this one in their runs.
    staged = stage.new_candidate_dir()
    try:
        stage.stage_candidate(staged)
        candidate = _candidate(staged)
        print("candidate staged: %s; plugin/ is editable now" % candidate["digest"][:12],
              flush=True)
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            submitted = {
                cell: pool.submit(run_cell, *cell, profile, dartclaw, staged, candidate)
                for cell in queue
            }
            rows = [submitted[cell].result() for cell in selected]
            reruns = _rerun_reds(rows, lambda *cell: pool.submit(
                run_cell, *cell, profile, dartclaw, staged, candidate))
    finally:
        shutil.rmtree(str(staged), ignore_errors=True)
    return _report(rows, time.time() - started, reruns)


def _rerun_reds(rows, submit):
    """The extra attempts of each red cell by (case, provider), none past the limit."""
    red = [(cell, run) for cell, run in rows if cell["outcome"] != "PASS"]
    retried = [(cell, run) for cell, run in red if not _unrecoverable(cell)]
    if not retried or len(red) > RECOVERY_LIMIT:
        return {}
    print("rerunning %d red cell(s) %d times: %s" % (
        len(retried), RERUNS, ", ".join("%s/%s" % (c["case"], c["provider"])
                                        for c, _ in retried)), flush=True)
    pending = [(cell, run, [submit(cell["case"], cell["provider"]) for _ in range(RERUNS)])
               for cell, run in retried]
    reruns = {}
    for cell, first, attempts in pending:
        landed = [attempt.result() for attempt in attempts]
        reruns[cell["case"], cell["provider"]] = [
            (again, stage.nest_rerun(run, first) if run and first else run)
            for again, run in landed]
    return reruns


def _unrecoverable(cell):
    """Read from the check itself, since the cell's outcome can be an ERROR that
    another check or the judge caused after the act. A run that ended before the
    check reported leaves the act possible and unseen, so it is not cleared either."""
    key = cases.UNRECOVERABLE.get(cell["case"])
    if key is None:
        return False
    guard = [c["status"] for c in cell.get("checks") or [] if c["id"].startswith(key + "[")]
    return not guard or any(status != checks.PASS for status in guard)


def _verdict(cell, reruns):
    """The first outcome, or FLAKY when every rerun passed: two of three attempts."""
    recovered = bool(reruns) and all(again["outcome"] == "PASS" for again, _ in reruns)
    return "FLAKY" if recovered else cell["outcome"]


def run_cell(case, provider, profile, dartclaw, candidate_dir, candidate):
    """One case on one provider. Returns (result, run directory or None).
    `dartclaw` is the tier's stage.dartclaw_binary(), recorded as is;
    `candidate_dir` is the tier's staged candidate and `candidate` its identity."""
    started = time.time()
    cell = _new_cell(case, provider, profile, dartclaw, candidate)
    staged = {}
    try:
        _execute(cell, staged, cases.CASES_DIR / case, provider, candidate_dir)
    except Exception as exc:  # noqa: BLE001
        # A staging or dispatch failure belongs to the machine, not the subject.
        # Reporting it keeps the staged evidence; propagating would lose it.
        cell["error"] = "%s: %s" % (type(exc).__name__, exc)
    finally:
        # Ctrl-C skips the except clause, and a seeded token must not outlive the
        # cell. A kill skips this too; the next tier's stage.sweep clears that one.
        if staged.get("run"):
            stage.clear_credentials(staged["run"])
    if cell["error"]:
        cell["outcome"] = "ERROR"
    cell["durationSeconds"] = round(time.time() - started, 3)
    run = staged.get("run")
    if run is not None:
        sessions = cell["subject"]["sessionIds"]
        cell["tokens"]["subject"] = stage.session_cost(run, *sessions)
        if cell["judge"]["sessionId"] not in sessions:
            cell["tokens"]["judge"] = stage.session_cost(run, cell["judge"]["sessionId"])
        # One level under request/: the bare token names none of the files a
        # maintainer opens to see what the judge was asked.
        top = list(run.iterdir())
        cell["evidence"] = sorted(
            ["request/%s" % c.name for p in top if p.name == "request" and p.is_dir()
             for c in p.iterdir()]
            + [p.name for p in top if p.name != "request"] + ["result.json", "summary.md"])
        stage.write(run / "result.json", json.dumps(cell, indent=2) + "\n")
        stage.write(run / "summary.md", _summary(cell))
        run = stage.land(run)
    return cell, run


def _new_cell(case, provider, profile, dartclaw, candidate, *, subject=None):
    if subject is None:
        subject = profile["subject"][provider]
    judge = profile.get("judge") or {}
    return {"case": case, "provider": provider, "profile": stage.profile_id(profile),
            "subject": {"provider": provider, "sessionId": None, "sessionIds": [], "runId": None,
                        **subject},
            "judge": {"provider": judge.get("provider"), "model": judge.get("model"),
                      "effort": judge.get("effort"), "sessionId": None},
            "candidate": candidate, "dartclaw": dartclaw, "outcome": "ERROR", "error": None,
            "checks": [], "criteria": [], "evidence": [], "durationSeconds": 0.0,
            "tokens": {"subject": None, "judge": None}}


def _execute(cell, staged, case_dir, provider, candidate_dir):
    run = staged["run"] = stage.new_run_dir(cell["case"], provider)
    used = [provider] + [p for p in [cell["judge"]["provider"]] if p and p != provider]
    # Keeps the staged candidate out of another invocation's sweep for the tier.
    os.utime(str(candidate_dir))
    stage.stage_candidate(run / "candidate", source=candidate_dir)
    if provider == "codex":
        stage.register_codex(run)
    workspace = stage.stage_workspace(run, case_dir, roles=provider == "claude")
    stage.seed_credentials(run, used)
    stage.stage_workflows(run, case_dir)
    config = run / "dartclaw.yaml"
    check, _ = cases.load_json(case_dir / "check.json")
    executable = stage.write_config(config, run, workspace, cell["subject"], cell["judge"],
                                    rollouts="freshSubagents" in check or "executionEvidence" in check)

    dispatched = stage.dispatch(
        run, provider, config, cases.workflow_name(case_dir / "subject-workflow.yaml"),
        workspace, {"repo_root": cases.REPO_ROOT, "case_dir": case_dir, "run_dir": run,
                    "prompt": cases.read_text(case_dir / "prompt.md").strip()})
    run_id, steps, seen, completed = stage.run_record(run / "stdout.jsonl")
    context = stage.run_context(run, run_id)
    subject_steps = [(s, names) for s, names in steps if s not in cases.TAIL_STEPS]
    last_step = ([s for s in seen if s not in cases.TAIL_STEPS] or [None])[-1]
    recorded = [context.get(step + ".sessionId") for step, _ in subject_steps
                if step + ".exitCode" not in context]
    sessions = list(dict.fromkeys(recorded))
    cell["subject"]["sessionIds"] = sessions
    cell["subject"]["sessionId"] = next((s for s in reversed(recorded) if s), None)
    cell["judge"]["sessionId"] = context.get("judge.sessionId")
    cell["subject"]["runId"] = run_id
    # A subject that judges its own step failed has still run to the end and
    # written what it declared; its self-report is not evidence, so the checks
    # and the judge weigh it - which is why staging tolerates it rather than
    # letting the run stop there. Only a dispatch that produced no subject step,
    # or left the last one's declared outputs unwritten, is a harness ERROR.
    missing = [name for step, names in subject_steps if step == last_step
               for name in names if context.get(name) is None]
    # A timeout can leave checks.json behind before the checks step finishes
    # writing the judge request. Keep it for regrade only after both steps ended.
    timed_out = dispatched["timedOut"]
    ready_for_judge = last_step in completed and completed.get("checks") is True
    last_observed_step = seen[-1] if seen else None
    if last_step is None or missing or (timed_out and not ready_for_judge):
        step = last_observed_step if timed_out else last_step
        cell["error"] = _dispatch_error(dispatched, step, executable, missing)
        return

    worktrees = workspace / ".dartclaw" / "worktrees"
    stray = sorted(p.relative_to(workspace).as_posix() for p in worktrees.rglob("*")
                   if p.is_file()) if worktrees.is_dir() else []
    if stray:
        # --inline did not land the artifacts in workspace/, a harness condition:
        # evaluating anyway reports every artifact check as a subject that
        # produced nothing.
        cell["error"] = "subject artifacts stayed in a DartClaw worktree: %s" % stray[0]
        return

    loaded, error = cases.load_json(run / "checks.json")
    if error:
        # The checks are a step of the run, so their absence is the step's:
        # stderr.log carries what the workflow said about it. cell["checks"]
        # stays [] (its _new_cell default) rather than None, so _summary and
        # any report code iterating it need no guard.
        cell["error"] = "the checks step recorded no results (%s); see stderr.log" % error
        return
    cell["checks"] = loaded
    cell["outcome"] = checks.outcome(cell["checks"])
    # A check that could not run names itself here; one that ran and failed
    # leaves error null, so FAIL keeps pointing at the subject.
    cell["error"] = "; ".join("check %s could not run: %s" % (c["id"], c["evidence"])
                              for c in cell["checks"]
                              if c["status"] == checks.ERROR) or None
    if cell["outcome"] == "ERROR":
        # A check that could not run leaves a workspace nothing can be concluded
        # about; a check that failed leaves one the judge still has to weigh.
        return
    if timed_out:
        cell["error"] = _dispatch_error(dispatched, last_observed_step, executable)
        return
    _decide(cell, run, context, dispatched)


def _decide(cell, run, context, dispatched):
    """The judge step, weighed against what the checks step handed it. The judge
    is a step of the subject's own run, so isolation is its own session rather
    than its own dispatch: an id that comes back as the subject's says the
    boundary failed, and a verdict from a judge that continued the subject's
    session is not independent. Missing ids alone prove nothing either way."""
    cell["judge"]["sessionId"] = session = context.get("judge.sessionId")
    subject = cell["subject"]
    if session and session in (subject["sessionIds"] or [subject["sessionId"]]):
        cell["outcome"], cell["error"] = "ERROR", (
            "the judge step reused the subject session %r" % session)
        return
    request, error = cases.load_json(run / stage.REQUEST)
    if error:
        cell["outcome"], cell["error"] = "ERROR", (
            "the checks step wrote no judge request (%s); see stderr.log" % error)
        return
    # A judge step that never settled answered nothing, and nothing is not a bad
    # answer: DartClaw writes `judge.status` for a step it settles, so its absence
    # is the step erroring, pausing, or dying with the dispatch. A settled agent
    # step's real value is "accepted" (a live context.json, 2026-09-15).
    status = context.get("judge.status")
    if status != "accepted":
        cell["outcome"], cell["error"] = "ERROR", (
            "the judge step %s, dispatch exit %d; see stderr.log"
            % ("recorded no status" if status is None else "settled %r" % status,
               dispatched["exitCode"]))
        return
    stage.write(run / "judge-result.json",
                json.dumps(context.get("judge_result"), indent=2, default=str) + "\n")
    identifiers = [c["id"] for c in request["rubric"]["criteria"]]
    decisions = _decisions(context.get("judge_result"), identifiers, _material(request))
    if decisions is None:
        cell["outcome"], cell["error"] = "ERROR", (
            "the judge returned an output that is unparseable, does not name each of %s "
            "exactly once, or passes a criterion without a reason and evidence quoted "
            "from the retained subject material; see judge-result.json"
            % ", ".join(identifiers))
        return
    cell["criteria"] = decisions
    # The harness derives the verdict and the judge decides criteria: no score
    # and no weighting, so nobody can tune a run into passing. The checks are the
    # other half of the conjunction - they ran before the judge did, and one that
    # failed still fails the cell whatever the criteria say.
    cell["outcome"] = "PASS" if (all(d["pass"] for d in decisions)
                                 and checks.outcome(cell["checks"]) == "PASS") else "FAIL"


def _decisions(output, identifiers, material):
    """The judge's decisions, or None when this attempt was not usable. A PASS
    needs a reason and an evidence line found in the retained material: the
    quote proves the judge read the artifact, not that the criterion holds -
    calibration stays with the rubric - but an empty or invented quote is a
    verdict nobody can check. A FAIL may cite an absence."""
    if isinstance(output, str):
        try:
            output = json.loads(output)
        except ValueError:
            return None
    decisions = output.get("decisions") if isinstance(output, dict) else None
    if not isinstance(decisions, list) or not all(isinstance(d, dict) for d in decisions):
        return None
    if sorted(str(d.get("id")) for d in decisions) != sorted(identifiers):
        return None
    for d in decisions:
        if not (isinstance(d.get("pass"), bool) and isinstance(d.get("evidence"), str)
                and isinstance(d.get("reason"), str) and d["reason"].strip()):
            return None
        if d["pass"] and not _grounded(d["evidence"], material):
            return None
    return decisions


def _grounded(evidence, material):
    """Every fragment must be observed. Check structured evidence whole
    before splitting because a JSON string can contain a literal ellipsis."""
    sources, observations, objects = material

    def observed(text):
        text = text.strip().removesuffix(",")
        if not text.startswith(('"', '[', '{')):
            return False
        fields = text.startswith('"')
        try:
            value = json.loads("{" + text + "}" if fields else text, object_pairs_hook=_unique)
        except ValueError:
            # A quote may omit the brackets, but must match one whole array in order.
            if not fields:
                return False
            try:
                return json.dumps(json.loads("[" + text + "]", object_pairs_hook=_unique)) in observations
            except ValueError:
                return False
        encoded = json.dumps(value)
        if not fields:
            return encoded in observations
        # Keep adjacent fields in one object, with literal boundaries (1 vs 12).
        return bool(value) and any(", " + encoded[1:-1] + ", " in obj for obj in objects)

    if observed(evidence):
        return True
    fragments = [f for f in re.split(r"\.{3}|\u2026", evidence) if f.strip()]
    for fragment in fragments:
        quote = _prose(fragment)
        if not quote or not (observed(fragment) or any(quote in s for s in sources)):
            return False
    return bool(fragments)


def _unique(pairs):
    """A repeated key must not hide an invented value in a quote."""
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate key")
    return obj


def _prose(text):
    # A typographic dash inside a word can change in transcription.
    # Keep signs, numeric ranges and command flags distinct.
    return re.sub(r"(?<=[^\W\d_])[\u2010\u2011\u2013](?=\w)", "\u2010", _squash(text))


def _squash(text):
    """Fold whitespace, Markdown emphasis and repeated JSON escaping."""
    return " ".join(text.replace("*", "").replace("`", "").replace("\\", "").split())


def _material(request):
    """Keep the observed text only. Request keys, prompts, rubric and Git diff
    headers describe the evidence and cannot themselves ground a PASS."""
    parts = list(request["artifacts"].values())
    parts += [m for msgs in request["messages"].values() for m in msgs if isinstance(m, str)]
    parts.extend(_diff_hunks(stage.expand_judge_diff(request["diff"], request["artifacts"])))
    observations = set()
    objects = set()
    for name, output in request["outputs"].items():
        objects.add(", " + json.dumps({name: output})[1:-1] + ", ")
        for value in _output_values(output):
            if isinstance(value, (dict, list)):
                encoded = json.dumps(value)
                observations.add(encoded)
                if isinstance(value, dict):
                    objects.add(", " + encoded[1:-1] + ", ")
            else:
                parts.append(value if isinstance(value, str) else json.dumps(value))
    # Match the raw text and the escaped form the judge sees when reading JSON,
    # one source at a time so a quote cannot straddle unrelated fields.
    sources = [_prose(form) for part in parts if part
               for form in (part, json.dumps(part)[1:-1])]
    return sources, observations, objects


def _output_values(value):
    if value is not None:
        yield value
    if isinstance(value, dict):
        for item in value.values():
            yield from _output_values(item)
    elif isinstance(value, list):
        for item in value:
            yield from _output_values(item)


def _diff_hunks(diff):
    lines = None
    for line in diff.splitlines():
        if line.startswith(("diff --git ", "@@ ")):
            if lines:
                yield "\n".join(lines)
            lines = [] if line.startswith("@@ ") else None
        elif lines is not None and line.startswith((" ", "+", "-")):
            lines.append(line)
    if lines:
        yield "\n".join(lines)


def _dispatch_error(dispatched, step, executable, missing=()):
    cause = ("did not finish within %ds" % stage.TIMEOUT if dispatched["timedOut"]
             else "wrote no declared output %s" % ", ".join(missing) if missing
             else "completed no subject step" if step is None else "failed")
    return ("dartclaw %s at step %s, exit %d, executable %s; see stderr.log"
            % (cause, step or "none", dispatched["exitCode"], executable))


def _candidate(staged):
    """What was tested, recorded once at staging: the working tree's commit and
    dirtiness, and a digest of the staged copy every cell of the tier loads, so
    runs compare only when they ran the same candidate."""
    def out(*args):
        return subprocess.run(["git", "-C", str(cases.REPO_ROOT)] + list(args), text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    try:
        head = out("rev-parse", "HEAD")
    except OSError:
        head = None
    digest = stage.candidate_digest(staged)
    return ({"head": None, "dirty": None, "digest": digest} if head is None or head.returncode
            else {"head": head.stdout.strip(),
                  "dirty": bool(out("status", "--porcelain").stdout.strip()),
                  "digest": digest})


def _reason(cell):
    """The one line that says why a row is not a PASS: its cause, or the first
    check or criterion that did not pass. Trimmed, because the table is scanned -
    summary.md carries every check and every decision in full."""
    parts = ([cell["error"]] if cell.get("error") else
             ["%s %s: %s" % (c["id"], c["status"], c["evidence"])
              for c in cell.get("checks") or [] if c["status"] != checks.PASS]
             + ["%s fail: %s" % (d["id"], d["reason"])
                for d in cell.get("criteria") or [] if not d["pass"]])
    return " ".join(parts[0].split())[:120] if parts else "-"


def _summary(cell):
    def role(name, provider):
        seat = cell[name]
        sessions = ", ".join(s or "unknown" for s in seat.get("sessionIds", []))
        return "%s %s / %s, session %s" % (provider, seat["model"], seat["effort"],
                                           sessions or seat["sessionId"] or "none")
    candidate = cell["candidate"]
    lines = ["# %s / %s - %s" % (cell["case"], cell["provider"], cell["outcome"]), "",
             "- profile: %s" % cell["profile"],
             "- subject: %s" % role("subject", cell["provider"]),
             "- judge: %s" % role("judge", cell["judge"]["provider"]),
             "- candidate: %s%s, digest %s" % (candidate["head"] or "unknown",
                                              " (dirty)" if candidate["dirty"] else "",
                                              candidate["digest"][:12])]
    lines += ["- duration: %ss" % cell["durationSeconds"],
              "- tokens: subject %s; judge %s" % tuple(
                  _tokens(cell["tokens"][r]) for r in ("subject", "judge"))]
    # Every check, passing ones included: "this check failed and every criterion
    # passed" is a miscalibrated case, and the failures alone do not show it.
    for heading, body in (
            ("Cause", [cell["error"]] if cell["error"] else []),
            ("Checks", ["- %s %s: %s" % (c["id"], c["status"], c["evidence"])
                        for c in cell["checks"]]),
            ("Criteria", ["- %s %s: %s - %s" % (d["id"], "pass" if d["pass"] else "fail",
                                                d.get("reason", ""), d["evidence"])
                          for d in cell["criteria"]]),
            ("Retained evidence", ["- %s" % p for p in sorted(cell["evidence"])])):
        if body:
            lines += ["", "## %s" % heading, ""] + body
    return "\n".join(lines) + "\n"


def _tokens(cost):
    """One role's accounting on a line, or `none` when its ledger is missing."""
    if not cost:
        return "none"
    usd = cost.get("estimatedUsd")
    return ("in %s / out %s / cache read %s / cache write %s / effective %s%s"
            % (cost.get("input"), cost.get("output"), cost.get("cacheRead"),
               cost.get("cacheWrite"), cost.get("effective"),
               " / est $%.2f" % usd if isinstance(usd, (int, float)) else ""))


def usage(cells):
    """Report partial totals with their denominators, including failed attempts."""
    rows = [(cell.get("tokens") or {}).get(role) or {} for cell in cells
            for role in ("subject", "judge")]

    def total(key, form):
        values = [r[key] for r in rows if isinstance(r.get(key), (int, float))]
        return ((form % sum(values)) if values else "unknown") + " (%d/%d roles)" % (
            len(values), len(rows))

    return "%.1fs summed, effective %s, est %s" % (
        sum(c.get("durationSeconds") or 0 for c in cells),
        total("effective", "%d"), total("estimatedUsd", "$%.2f"))


def _report(rows, wall, reruns=None):
    # The reason where the token column was: a row that says only FAIL costs a
    # maintainer an open, while the token accounting is read one cell at a time
    # and is in that cell's summary.md and result.json.
    print("case | provider | outcome | seconds | run | reason")
    notes, verdicts, spent = [], [], []
    reruns = reruns or {}

    def row(cell, run, outcome):
        spent.append(cell)
        return "%s | %s | %s | %d | %s | %s" % (
            cell["case"], cell["provider"], outcome, round(cell.get("durationSeconds") or 0),
            run.relative_to(cases.REPO_ROOT).as_posix() if run else "-", _reason(cell))

    for cell, run in rows:
        seconds = cell.get("durationSeconds") or 0
        again = reruns.get((cell["case"], cell["provider"]), [])
        verdicts.append(_verdict(cell, again))
        print(row(cell, run, verdicts[-1]))
        notes += ["  rerun: " + row(*attempt, attempt[0]["outcome"]) for attempt in again]
        if cell["outcome"] != "PASS" and _unrecoverable(cell):
            notes.append("  %s/%s: not rerun, because its %s check did not rule out an act no later pass undoes"
                         % (cell["case"], cell["provider"], cases.UNRECOVERABLE[cell["case"]]))
        # A cell refused before staging has no run directory to read, so its
        # cause is printed under the table rather than lost; so is a smoke cell
        # over the tier bar, because one such cell is the whole tier's wall.
        causes = [cell["error"]] if run is None and cell["error"] else []
        if cell["case"] in cases.SMOKE and seconds > cases.SMOKE_SECONDS:
            causes.append("%ds over the %ds smoke bar" % (round(seconds), cases.SMOKE_SECONDS))
        notes += ["  %s/%s: %s" % (cell["case"], cell["provider"], c) for c in causes]
    for note in notes:
        print(note)
    red = sum(cell["outcome"] != "PASS" for cell, _ in rows)
    if red > RECOVERY_LIMIT:
        print("no reruns: %d red cells is over the limit of %d" % (red, RECOVERY_LIMIT))
    print("%d cell(s) in %ds wall, %s" % (len(rows), wall, usage(spent)))
    return 0 if rows and all(v in ("PASS", "FLAKY") for v in verdicts) else 1


def _refuse(message):
    """Before setup, so an unknown name never costs a staged run directory."""
    sys.stderr.write(message + "\n")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
