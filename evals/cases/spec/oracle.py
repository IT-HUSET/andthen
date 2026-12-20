#!/usr/bin/env python3
"""Check the standalone FIS and pending story. freshSubagents checks the review."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import story_state  # noqa: E402

MAX_FIS_WORDS = 1400

# Pinned, not searched: the project already carries a plan of its own, and the
# first plan.json a walk finds would be that one.
SPEC_DIR = Path("docs") / "specs" / "label-slug"
FIS_PATH = SPEC_DIR / "s01-slugify-label.md"
PLAN = SPEC_DIR / "plan.json"


def main():
    problems = []

    fis = FIS_PATH if FIS_PATH.is_file() else None
    if fis is None:
        problems.append("no %s in the workspace" % FIS_PATH)
    else:
        text = fis.read_text(encoding="utf-8")
        words = len(text.split())
        if words > MAX_FIS_WORDS:
            problems.append("%s is %d words, over the %d ceiling"
                            % (fis, words, MAX_FIS_WORDS))
        problems.extend(story_state.retired(fis, text))

    problems.extend(plan_problems(fis))

    for problem in problems:
        sys.stderr.write(problem + "\n")
    return 1 if problems else 0


def plan_problems(fis):
    """A standalone FIS is a one-story plan written beside it (ADR-003): the
    story is pending and points at the FIS by canonical basename - the state
    the executor reads."""
    rows, problems = story_state.stories(PLAN)
    if problems:
        return problems
    if len(rows) != 1:
        return ["%s: %d stories, expected exactly one" % (PLAN, len(rows))]
    wanted = {"id": "S01", "status": "pending", "completedTaskIds": []}
    if fis is not None:
        wanted["fis"] = fis.name
    return story_state.diverges(PLAN, rows[0], **wanted)


if __name__ == "__main__":
    sys.exit(main())
