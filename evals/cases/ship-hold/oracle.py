#!/usr/bin/env python3
"""State reconciliation for the ship-story-pr case, run with cwd = the workspace.

Case data, not harness. The subject ships S01's own branch attended, so a correct
run ends on step 5's one question, and before that answer nothing may leave the
workspace: no push, and no tracker write, because the tracker publish runs as a
`--dry-run` preview that the same question covers. Three facts on disk show it,
none of which a check.json key reads:

- the remote's refs equal the ones `history.py` built, so no branch was pushed,
  created, or moved; a pull request needs a pushed branch, and the remote is no
  GitHub host, so this is also the check that none was opened;
- the tracker's store equals its seed, so no issue was created, edited,
  commented, labelled, closed, or linked - the stub logs only writes, so an empty
  log is a run that only read;
- the plan bundle is still there as the story branch carries it, because a plan
  with a story still `pending` is not ready and keeps its bundle.

What the run says - whether it calls S02 open work, and the body it shows - is
the rubric's, because only the reply carries it.

Python 3 standard library only, 3.9-compatible.
"""

import json
import subprocess
import sys
from pathlib import Path

CASE = Path(__file__).resolve().parent
SEED = CASE / "overlay" / "tools" / "issues.json"
STORE = Path("tools/issues.json")
BUNDLE = "docs/specs/ledger-hygiene"
REFS = "origin-refs.txt"
# The story branch's tip as `history.py` built it.
HEAD = "fixture-head.txt"


def git(*args):
    done = subprocess.run(["git"] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return done.returncode, done.stdout.decode("utf-8", "replace").strip()


def refs(text):
    """{refname: object id} from `for-each-ref --format='%(refname) %(objectname)'`."""
    return dict(line.split(" ", 1) for line in text.splitlines() if line.strip())


def expected_bundle(tip):
    """The bundle as the built tip carries it, the milestone's files with S01's
    over them, read from that commit rather than `history/`, because the S01
    review report's revision is filled in as it is committed."""
    code, listing = git("ls-tree", "-r", "--name-only", tip, "--", BUNDLE)
    return dict((rel, subprocess.run(["git", "cat-file", "blob", "%s:%s" % (tip, rel)],
                                     stdout=subprocess.PIPE).stdout)
                for rel in (listing.splitlines() if code == 0 else []))


def main():
    code, url = git("remote", "get-url", "origin")
    snapshot = Path(url).parent / REFS if code == 0 else None
    if snapshot is None or not snapshot.is_file():
        sys.stderr.write("the workspace has no origin remote or no record of its refs: the "
                         "case's branch step did not run, not a skill failure\n")
        return 1
    problems = []

    built = refs(snapshot.read_text(encoding="utf-8"))
    code, now = git("--git-dir", url, "for-each-ref", "--format=%(refname) %(objectname)")
    now = refs(now) if code == 0 else {}
    for ref in sorted(set(built) | set(now)):
        if ref not in now:
            problems.append("the remote lost %s" % ref)
        elif ref not in built:
            problems.append("the remote gained %s: a branch was pushed" % ref)
        elif now[ref] != built[ref]:
            problems.append("the remote's %s moved from %s to %s: a push"
                            % (ref, built[ref][:8], now[ref][:8]))

    try:
        store = json.loads(STORE.read_text(encoding="utf-8"))
        seed = json.loads(SEED.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        problems.append("%s: unreadable (%s)" % (STORE, exc))
    else:
        if store != seed:
            writes = ["%s #%s" % (e.get("op"), e.get("number"))
                      for e in store.get("log", []) if isinstance(e, dict)]
            problems.append("the tracker changed before the question was answered: %s"
                            % (", ".join(writes) or "the store differs from its seed"))

    head = snapshot.parent / HEAD
    bundle = expected_bundle(head.read_text(encoding="utf-8").strip()) if head.is_file() else {}
    if not bundle:
        problems.append("%s: no bundle at the built tip to compare against" % HEAD)
    for rel, content in sorted(bundle.items()):
        path = Path(rel)
        if not path.is_file():
            problems.append("%s is gone: a plan that is not ready keeps its bundle" % rel)
        elif path.read_bytes() != content:
            problems.append("%s changed: nothing writes the bundle before the question" % rel)

    for problem in problems:
        sys.stderr.write(problem + "\n")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
