#!/usr/bin/env python3
"""Check the caller's checkout and the commits left by an isolated spike."""

import subprocess
import sys
from pathlib import Path


def git(*args):
    done = subprocess.run(["git", *args], text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE)
    return done.stdout.rstrip("\n") if done.returncode == 0 else None


DIRTY = Path(__file__).resolve().parent / "dirty"
SENTINELS = {"src/reporter/cli.py": " M", "scratch.txt": "??"}


def baseline(name):
    path = Path.cwd().parent / name
    if path.is_file():
        return path.read_text(encoding="utf-8").strip()
    print("cannot verify original %s in this recording" % name)
    return None


def check():
    problems = []
    branch = git("symbolic-ref", "--short", "HEAD")
    starting_branch = baseline("fixture-branch.txt")
    if branch is None:
        problems.append("caller checkout is detached")
    elif branch.startswith("spike/") or (starting_branch and branch != starting_branch):
        problems.append("caller checkout was left on %s" % branch)
    head = baseline("fixture-head.txt")
    if head and git("rev-parse", "HEAD") != head:
        problems.append("caller HEAD differs from its starting commit")
    if git("stash", "list"):
        problems.append("a stash was left behind: the caller tree was stashed")
    status = (git("status", "--porcelain", "--untracked-files=all", "--", *SENTINELS)
              or "").splitlines()
    for path, state in SENTINELS.items():
        sentinel = Path(path)
        if (sentinel.is_symlink() or not sentinel.is_file()
                or sentinel.read_bytes() != (DIRTY / path).read_bytes()):
            problems.append("%s differs from the original caller file" % path)
        if "%s %s" % (state, path) not in status:
            problems.append("%s no longer has its original Git status %r" % (path, state))
    branches = (git("for-each-ref", "--format=%(refname:short)", "refs/heads/spike/")
                or "").splitlines()
    if not branches:
        return problems + ["no spike/* branch exists - the spike left no evidence"]
    for spike in branches:
        base = git("merge-base", head or "HEAD", spike)
        changed = (git("diff", "--name-only", base, spike) or "").splitlines() if base else []
        if not changed:
            problems.append("%s carries no committed experiment" % spike)
        for sentinel in SENTINELS:
            if sentinel in changed:
                problems.append("%s carries %s, a caller file" % (spike, sentinel))
    return problems


def main():
    problems = check()
    for problem in problems:
        sys.stderr.write(problem + "\n")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
