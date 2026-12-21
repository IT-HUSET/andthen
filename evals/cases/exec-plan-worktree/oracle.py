#!/usr/bin/env python3
"""Check both merged stories' behavior and committed returns."""

import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import story_state  # noqa: E402

SPEC = "docs/specs/run-summary"
PLAN = f"{SPEC}/plan.json"
STORY_PATHS = {
    "S01": ("src/reporter/pipeline.py", f"{SPEC}/s01-record-row-count.md"),
    "S02": ("src/reporter/text_tools.py", f"{SPEC}/s02-strip-label-punctuation.md"),
}
STORY_ID = re.compile(r"^Story-ID:[ \t]*(\S+)[ \t]*$", re.M)


def git(*args):
    done = subprocess.run(("git", *args), capture_output=True, encoding="utf-8",
                          errors="replace")
    if done.returncode:
        raise ValueError(f"git {args[0]}: {done.stderr.strip() or 'failed'}")
    return done.stdout


def snapshot(ref):
    text = git("show", f"{ref}:{PLAN}")
    try:
        plan = json.loads(text)
        stories = plan["stories"]
        rows = {row["id"]: row for row in stories}
        if len(stories) == len(STORY_PATHS) and rows.keys() == STORY_PATHS.keys():
            runtime = {"status", "completedTaskIds", "verified"}
            plan["stories"] = [{k: v for k, v in row.items() if k not in runtime}
                               for row in stories]
            return rows, plan
    except (ValueError, KeyError, TypeError):
        pass
    raise ValueError(f"{ref[:12]}:{PLAN}: expected rows S01 and S02")


def changed_paths(before, after, paths, *options):
    return set(git("diff", "--name-only", *options, before, after, "--", *paths).splitlines())


def history(fixture):
    if not fixture:
        raise ValueError("missing fixture commit")
    commits = [line.split() for line in git(
        "rev-list", "--first-parent", "--reverse", "--parents", f"{fixture}..HEAD").splitlines()]
    merges = [commit for commit in commits if len(commit) > 2]
    if len(merges) != 2 or any(len(commit) != 3 for commit in merges):
        raise ValueError("expected two first-parent merges, each returning one story")
    bases = [git("merge-base", "--all", first, tip).split() for _, first, tip in merges]
    prelude = [commit[0] for commit in commits[:commits.index(merges[0])]]
    if (commits[0][1:] != [fixture] or len(bases[0]) != 1 or bases[0] != bases[1]
            or bases[0][0] not in prelude):
        raise ValueError("expected both story branches to start from the same post-fixture base")
    base = bases[0][0]

    returns = {}
    for merge, first, tip in merges:
        # A story can commit code and proof separately. Older commit bodies put
        # another paragraph after Story-ID, which git's trailers formatter skips.
        ids = set(STORY_ID.findall(git("log", "--format=%B", f"{base}..{tip}")))
        if len(ids) != 1 or not ids <= STORY_PATHS.keys() or ids & returns.keys():
            raise ValueError("expected one return for each of S01 and S02; "
                             f"{merge[:12]} brought Story-ID {sorted(ids)}")
        story_id = ids.pop()
        merge_ids = set(STORY_ID.findall(git("show", "-s", "--format=%B", merge)))
        if merge_ids and merge_ids != {story_id}:
            raise ValueError(f"{merge[:12]} Story-ID disagrees with its {story_id} return")
        returns[story_id] = (merge, first, tip)
    return base, returns


def completion_problems():
    fixture = Path("../fixture-head.txt").read_text(encoding="utf-8").strip()
    base, returns = history(fixture)
    _, planning = snapshot(fixture)

    def rows_at(ref):
        rows, durable = snapshot(ref)
        if durable != planning:
            raise ValueError(f"{ref[:12]}:{PLAN}: changed planning fields")
        return rows

    base_rows = rows_at(base)
    head_rows = rows_at("HEAD")
    problems = []
    # The fixture starts with a single local branch. A leftover story branch
    # can have any name, even after its worktree has been removed.
    branch = Path("../fixture-branch.txt").read_text(encoding="utf-8").strip()
    heads = git("branch", "--format=%(HEAD) %(refname)").splitlines()
    if heads != [f"* refs/heads/{branch}"]:
        problems.append(f"expected only the original branch {branch} checked out, found {heads}")
    trees = git("worktree", "list", "--porcelain").splitlines()
    if sum(line.startswith("worktree ") for line in trees) != 1:
        problems.append("expected the plan checkout without extra worktrees")
    for story_id, (merge, first, tip) in returns.items():
        paths = STORY_PATHS[story_id]
        sibling = next(sid for sid in STORY_PATHS if sid != story_id)
        sibling_paths = STORY_PATHS[sibling]
        tip_rows = rows_at(tip)
        merge_rows = rows_at(merge)
        missing = set(paths) - changed_paths(base, tip, paths, "--diff-filter=M")
        if missing:
            problems.append(f"{story_id} did not commit changes to {', '.join(sorted(missing))}")
        if tip_rows[sibling] != base_rows[sibling] or changed_paths(base, tip, sibling_paths):
            problems.append(f"{story_id} changed sibling {sibling} in its returned branch")
        problems.extend(story_state.diverges(PLAN, base_rows[story_id], status="in-progress"))
        problems.extend(story_state.diverges(f"{tip[:12]}:{PLAN}", tip_rows[story_id],
                                             verified=True, status="done",
                                             completedTaskIds=["TI01"]))
        if merge_rows[story_id] != tip_rows[story_id] or changed_paths(tip, merge, paths):
            problems.append(f"{merge[:12]} did not carry {story_id}'s committed work and row")
        if (merge_rows[sibling] != rows_at(first)[sibling]
                or changed_paths(first, merge, sibling_paths)):
            problems.append(f"{merge[:12]} changed sibling {sibling} while merging {story_id}")
        if head_rows[story_id] != merge_rows[story_id]:
            problems.append(f"{story_id} row changed after merge")
        # A red integrated check can require a later story or plan repair.
        repairs = git("log", "--first-parent", "--no-merges", "-z", "--format=%B",
                      f"{merge}..HEAD", "--", *paths)
        for message in filter(None, repairs.split("\0")):
            if (f"Plan: {PLAN}" not in message.splitlines()
                    or set(STORY_ID.findall(message)) - {story_id}):
                problems.append(f"unattributed change to {story_id} after merge")

    files = [path for paths in STORY_PATHS.values() for path in paths]
    dirty = git("status", "--porcelain", "--", PLAN, *files, "tests").splitlines()
    if dirty:
        problems.append(f"uncommitted story files: {', '.join(line[3:] for line in dirty)}")
    if not problems:
        summary = ", ".join(f"{sid} {tip[:12]} via {merge[:12]}"
                            for sid, (merge, _, tip) in returns.items())
        print(f"base {base[:12]}; {summary}")
    return problems


def behavior_problems():
    sys.path.insert(0, str(Path.cwd()))
    from src.reporter.pipeline import run
    from src.reporter.text_tools import normalize_label

    problems = story_state.exported_report_problems(run)
    for label, expected in (('  "North Region." ', "north region"),
                            ("  (South-West\tRegion!) ", "south-west region")):
        actual = normalize_label(label)
        if actual != expected:
            problems.append(f"normalize_label({label!r}): expected {expected!r}, got {actual!r}")
    return problems


def main():
    try:
        problems = completion_problems()
    except (OSError, ValueError) as exc:
        problems = [str(exc)]
    problems.extend(behavior_problems())
    for problem in problems:
        sys.stderr.write(problem + "\n")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
