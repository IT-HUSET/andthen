"""Regrade a retained subject's evidence in a fresh judge-only workflow."""

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

from evals import cases, checks, run, stage

EVIDENCE_FIELDS = ("prompt", "artifacts", "diff", "omitted", "outputs", "messages")


def _read_json(path):
    value, error = cases.load_json(path)
    if error:
        raise ValueError(error)
    return value


def _sha(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode("utf-8")).hexdigest()


def _read_source(source, rubric_file):
    original = _read_json(source / "result.json")
    if (not isinstance(original, dict) or "regrade" in original
            or original.get("outcome") not in ("PASS", "FAIL", "ERROR")
            or not isinstance(original.get("case"), str)
            or original.get("provider") not in cases.PROVIDERS
            or not isinstance(original.get("subject"), dict)
            or not isinstance(original.get("candidate"), dict)):
        raise ValueError("result.json: expected metadata from a retained eval cell")
    candidate = original["candidate"]
    if (not {"head", "dirty", "digest"}.issubset(candidate)
            or not isinstance(candidate["digest"], str) or not candidate["digest"]):
        raise ValueError("result.json: missing candidate metadata")
    saved_checks = _read_json(source / "checks.json")
    if not isinstance(saved_checks, list) or not all(
            isinstance(item, dict) and isinstance(item.get("id"), str)
            and isinstance(item.get("evidence"), str)
            and item.get("status") in (checks.PASS, checks.FAIL, checks.ERROR)
            for item in saved_checks):
        raise ValueError("checks.json: invalid check results")
    # The runner records checks in result.json after validating the subject
    # finished. A loose checks file can also exist after a partial subject run.
    if original.get("checks") != saved_checks or checks.outcome(saved_checks) == "ERROR":
        raise ValueError("the original run did not accept the saved subject and checks")
    request = _read_json(source / stage.REQUEST)
    if not isinstance(request, dict) or any(key not in request for key in EVIDENCE_FIELDS):
        raise ValueError("judge-request.json: missing fields from the frozen evidence")
    evidence = {key: request[key] for key in EVIDENCE_FIELDS}
    if (not isinstance(evidence["prompt"], str) or not isinstance(evidence["diff"], str)
            or not isinstance(evidence["omitted"], list)
            or not isinstance(evidence["outputs"], dict)
            or not isinstance(evidence["artifacts"], dict)
            or not all(isinstance(text, str) for text in evidence["artifacts"].values())
            or not isinstance(evidence["messages"], dict)
            or not all(isinstance(messages, list) for messages in evidence["messages"].values())):
        raise ValueError("judge-request.json: invalid frozen evidence")
    if not evidence["outputs"] and not any(
            isinstance(message, str) and message.strip()
            for messages in evidence["messages"].values() for message in messages):
        raise ValueError("judge-request.json: no subject material")
    if "followUps" in request:
        follow_ups = request["followUps"]
        messages = evidence["messages"]
        if not isinstance(follow_ups, dict) or not all(
                step in messages and isinstance(turns, list) and all(
                    isinstance(turn, dict) and isinstance(turn.get("text"), str)
                    and type(turn.get("afterReplies")) is int
                    and 0 <= turn["afterReplies"] <= len(messages[step])
                    for turn in turns)
                for step, turns in follow_ups.items()):
            raise ValueError("judge-request.json: invalid frozen follow-ups")
        evidence["followUps"] = follow_ups
    original_rubric = request.get("rubric")
    rubric = _read_json(rubric_file) if rubric_file else original_rubric
    errors = cases.rubric_errors(original_rubric) + cases.rubric_errors(rubric)
    if errors:
        raise ValueError(errors[0])
    provenance = {
        "source": str(source), "sourceOutcome": original["outcome"],
        "sourceProfile": original.get("profile"), "sourceDartclaw": original.get("dartclaw"),
        "sourceRubricSha256": _sha(original_rubric), "rubricSha256": _sha(rubric),
        "evidenceSha256": _sha(evidence), "checksSha256": _sha(saved_checks),
    }
    return original, saved_checks, dict(evidence, rubric=rubric), provenance


def _dispatch_judge(cell, work, request):
    judge = cell["judge"]
    provider = judge["provider"]
    workspace = work / "workspace"
    workspace.mkdir()
    stage.git(workspace, "init", "-q", "--template=")
    stage.write(work / stage.REQUEST, json.dumps(request, indent=2) + "\n")
    stage.write(work / "checks.json", json.dumps(cell["checks"], indent=2) + "\n")
    name = stage.stage_regrade_workflow(work, provider)
    if provider == "codex":
        stage.register_codex(work, load_candidate=False)
    stage.seed_credentials(work, [provider])
    config = work / "dartclaw.yaml"
    executable = stage.write_config(config, work, workspace, judge, judge, load_candidate=False)
    dispatched = stage.dispatch(work, provider, config, name, workspace, {"run_dir": work})
    run_id, _, _, _ = stage.run_record(work / "stdout.jsonl")
    if dispatched["timedOut"]:
        cell["error"] = run._dispatch_error(dispatched, "judge", executable)
        return
    if not isinstance(run_id, str) or not run_id or run_id in (".", "..") or Path(run_id).name != run_id:
        cell["error"] = "DartClaw did not record a valid judge-only run id; see stderr.log"
        return
    run._decide(cell, work, stage.run_context(work, run_id), dispatched)


def _regrade(original, saved_checks, request, provenance, profile_name, profile):
    started = time.monotonic()
    cell = run._new_cell(original["case"], original["provider"], profile_name, profile,
                         stage.dartclaw_binary(), original["candidate"])
    cell["subject"].update(original["subject"])
    cell["checks"] = saved_checks
    cell["regrade"] = provenance
    work = stage.new_run_dir(stage.REGRADE_LANE, cell["judge"]["provider"])
    try:
        _dispatch_judge(cell, work, request)
    except Exception as exc:
        cell["error"] = "%s: %s" % (type(exc).__name__, exc)
    finally:
        stage.clear_credentials(work)
    if cell["error"]:
        cell["outcome"] = "ERROR"
    cell["durationSeconds"] = round(time.monotonic() - started, 3)
    cell["tokens"]["judge"] = stage.session_cost(work, cell["judge"]["sessionId"])
    cell["evidence"] = sorted([p.name if p.name != "request" else stage.REQUEST
                               for p in work.iterdir()] + ["result.json", "summary.md"])
    stage.write(work / "result.json", json.dumps(cell, indent=2) + "\n")
    stage.write(work / "summary.md",
                "Judge-only regrade of %s. Original outcome %s.\n"
                "The verdict applies to the evidence captured in that run.\n\n"
                % (provenance["source"], provenance["sourceOutcome"]) + run._summary(cell))
    return cell, stage.land(work)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python3 -m evals.regrade")
    parser.add_argument("run", type=Path, help="directory of a retained eval cell")
    parser.add_argument("--rubric", type=Path, help="alternative rubric for the same frozen evidence")
    parser.add_argument("--profile", default="default", help="judge profile from evals/profiles.json")
    args = parser.parse_args(argv)
    try:
        source = args.run.resolve()
        original, saved_checks, request, provenance = _read_source(source, args.rubric)
        profile = stage.ready_profile(args.profile)
    except (KeyError, OSError, ValueError) as exc:
        print("regrade: %s" % exc.args[0], file=sys.stderr)
        return 2
    cell, retained = _regrade(original, saved_checks, request, provenance, args.profile, profile)
    print("regrade %s | %s | %s" % (cell["outcome"], cell["case"], retained))
    if cell["error"]:
        print(cell["error"], file=sys.stderr)
    return 0 if cell["outcome"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
