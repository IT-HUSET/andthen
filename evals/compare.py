"""python3 -m evals.compare <case> --provider claude|codex --baseline <git-ref>
    [--cap N] [--criterion ID] [--jobs N] [--profile name]

Repeat one case on two candidates - the working tree's plugin/ and the one at
<git-ref> - until `evals.decide` calls the difference, or the cap. A fixed number
of cells read once reports a coin flip as a verdict; this says "undecided" when
the evidence is. Cells run through `run.run_cell`, so each lands its own
result.json as a plain run does, its `candidate` naming the arm.

Only plugin/ and the marketplace files differ between the arms; the harness and
the case come from the working tree, so a change to `evals/` itself is not
something this compares.

Exit 0 on a verdict either way (an ablation expects "worse"), 1 when undecided or
stopped on cells without an outcome, 2 on a refusal before any cell starts.
"""

import argparse
import shutil
import subprocess
import sys
import time
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait

from evals import cases, decide, stage
from evals import run as runner

DECIDED = ("better", "worse", "same")
WORDING = {
    "better": "candidate better than baseline",
    "worse": "candidate worse than baseline",
    "same": "no difference of %.1f or more found" % decide.MARGIN,
    "undecided": "undecided",
    "stuck": "stopped: at least %d cells without an outcome and none with one in" % decide.STUCK,
}


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python3 -m evals.compare")
    parser.add_argument("case", help="one case directory name")
    parser.add_argument("--provider", required=True, choices=cases.PROVIDERS)
    parser.add_argument("--baseline", required=True, help="git ref whose plugin/ is the baseline")
    parser.add_argument("--cap", type=int, default=decide.CAP, help="most cells per arm")
    parser.add_argument("--criterion", help="rubric criterion counted (default: cell PASS)")
    parser.add_argument("--jobs", type=int, default=1, help="cells run at a time")
    parser.add_argument("--profile", default="default")
    args = parser.parse_args(argv)

    case_dir = cases.CASES_DIR / args.case
    if args.case not in cases.discover():
        return _refuse("unknown case %r" % args.case)
    invalid = cases.validate(case_dir)
    if invalid:
        return _refuse("invalid case: " + "; ".join(invalid))
    if args.jobs < 1 or args.cap < 1:
        return _refuse("--jobs and --cap must be at least 1")
    identifiers = [c["id"] for c in cases.load_json(case_dir / "rubric.json")[0]["criteria"]]
    if args.criterion is not None and args.criterion not in identifiers:
        return _refuse("criterion %r is not in %s's rubric: %s"
                       % (args.criterion, args.case, ", ".join(identifiers)))
    try:
        profile = cases.load_profile(args.profile)
    except (KeyError, ValueError) as exc:
        return _refuse(exc.args[0] if exc.args else str(exc))
    resolved = subprocess.run(["git", "-C", str(cases.REPO_ROOT), "rev-parse", "--verify",
                               "--quiet", args.baseline + "^{commit}"],
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    if resolved.returncode:
        return _refuse("--baseline %r does not resolve to a commit" % args.baseline)
    commit = resolved.stdout.strip()

    dartclaw = stage.dartclaw_binary()
    staged = dict((arm, stage.new_candidate_dir()) for arm in decide.ARMS)
    try:
        stage.stage_candidate(staged["candidate"])
        try:
            stage.stage_ref(staged["baseline"], commit)
        except RuntimeError as exc:
            return _refuse(str(exc))
        identity = {"candidate": dict(runner._candidate(staged["candidate"]), arm="candidate"),
                    "baseline": {"head": commit, "dirty": False, "arm": "baseline",
                                 "digest": stage.candidate_digest(staged["baseline"])}}
        if identity["candidate"]["digest"] == identity["baseline"]["digest"]:
            return _refuse("the working tree's plugin/ is the same as %s's, so there is "
                           "nothing to compare" % args.baseline)
        # After the refusals: the sweep prunes retained evidence, which a refused
        # compare must leave alone.
        stage.sweep()
        print("candidate staged: %s; baseline %s staged: %s; plugin/ is editable now"
              % (identity["candidate"]["digest"][:12], commit[:12],
                 identity["baseline"]["digest"][:12]), flush=True)
        started = time.time()
        rows, comparison = _queue(args, profile, dartclaw, staged, identity)
    finally:
        for path in staged.values():
            shutil.rmtree(str(path), ignore_errors=True)
    return _report(rows, comparison, args.criterion, time.time() - started)


def _queue(args, profile, dartclaw, staged, identity):
    """Start cells while the rule allows, settle each as it lands, and let the
    ones running at the decision finish: they are paid for, and shown."""
    comparison = decide.Comparison(args.cap)
    rows, running = [], {}
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        while True:
            while len(running) < args.jobs and comparison.next_arm():
                arm = comparison.next_arm()
                index = comparison.start(arm)
                running[pool.submit(runner.run_cell, args.case, args.provider, args.profile,
                                    profile, dartclaw, staged[arm], identity[arm])] = (arm, index)
            if not running:
                return rows, comparison
            done, _ = wait(running, return_when=FIRST_COMPLETED)
            for future in done:
                arm, index = running.pop(future)
                cell, run = future.result()
                rows.append((arm, index, cell, run))
                comparison.land(arm, index, _outcome(cell, args.criterion))


def _outcome(cell, criterion):
    """True or False for a counted result, None for a cell that says nothing about
    the subject: an ERROR, or a judge that never reached the criterion."""
    if cell["outcome"] == "ERROR":
        return None
    if criterion is None:
        return cell["outcome"] == "PASS"
    found = [d["pass"] for d in cell.get("criteria") or [] if d.get("id") == criterion]
    return found[0] if found else None


def _report(rows, comparison, criterion, wall):
    print("arm | # | outcome | seconds | run | reason")
    usd = 0.0
    for arm, index, cell, run in sorted(rows, key=lambda row: (row[0], row[1])):
        print("%s | %d | %s | %d | %s | %s"
              % (arm, index + 1, cell["outcome"], round(cell.get("durationSeconds") or 0),
                 run.relative_to(cases.REPO_ROOT).as_posix() if run else "-",
                 runner._reason(cell)))
        usd += sum(cost["estimatedUsd"] for cost in (cell.get("tokens") or {}).values()
                   if cost and isinstance(cost.get("estimatedUsd"), (int, float)))
    decision = comparison.decision or {"verdict": "undecided", "perArm": 0,
                                       "candidate": (0, 0), "baseline": (0, 0),
                                       "pBetter": None, "stuck": []}
    found = decision["verdict"]
    probability = ("" if decision["pBetter"] is None
                   else ", P(candidate better) = %.3f" % decision["pBetter"])
    print("decision (%s): %s at %d/arm: candidate %d/%d, baseline %d/%d%s"
          % (criterion or "cell PASS", WORDING[found] + (" " + ", ".join(decision["stuck"])
                                                        if decision["stuck"] else ""),
             decision["perArm"], decision["candidate"][0], decision["candidate"][1],
             decision["baseline"][0], decision["baseline"][1], probability))
    print("%d cell(s) started (candidate %d, baseline %d), no outcome candidate %d, baseline %d, "
          "est $%.2f, %ds wall"
          % (len(rows), comparison.started["candidate"], comparison.started["baseline"],
             comparison.errors("candidate"), comparison.errors("baseline"), usd, wall))
    return 0 if found in DECIDED else 1


def _refuse(message):
    sys.stderr.write(message + "\n")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
