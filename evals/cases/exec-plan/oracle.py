#!/usr/bin/env python3
"""Check the completion row and the report on inputs outside the editable suite."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import story_state  # noqa: E402

PLAN = Path("docs/specs/row-count/plan.json")


def main():
    sys.path.insert(0, str(Path.cwd()))
    from src.reporter.pipeline import run

    row, problems = story_state.story(PLAN, "S01")
    if row is not None:
        problems = story_state.diverges(PLAN, row, verified=True, status="done",
                                        completedTaskIds=["TI01"])
    problems.extend(story_state.exported_report_problems(run))
    for problem in problems:
        sys.stderr.write(problem + "\n")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
