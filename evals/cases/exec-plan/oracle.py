#!/usr/bin/env python3
"""Check the completion row and the report on inputs outside the editable suite."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import story_state  # noqa: E402

PLAN = Path("docs/specs/row-count/plan.json")


def proof_problems(pipeline):
    """Break each outcome alone. One surviving test must not hide another's removal."""
    run = pipeline.run

    def broken(source, root, name):
        if fault == "reserved path" and Path(name).parts[:1] == ("rows.txt",):
            return Path(root) / name
        report = run(source, root, name)
        if fault == "wrong count":
            (Path(root) / "rows.txt").write_text("0", encoding="utf-8")
        return report

    # Install before the tests import run, including by name.
    pipeline.run = broken
    for fault in ("wrong count", "reserved path"):
        suite = unittest.defaultTestLoader.loadTestsFromName("tests.test_pipeline")
        result = unittest.TestResult()
        suite.run(result)
        if result.errors or not result.failures:
            yield f"tests.test_pipeline needs an assertion failure for {fault}"


def main():
    sys.path.insert(0, str(Path.cwd()))
    from src.reporter import pipeline

    row, problems = story_state.story(PLAN, "S01")
    if row is not None:
        problems = story_state.diverges(PLAN, row, verified=True, status="done",
                                        completedTaskIds=["TI01"])
    problems.extend(story_state.row_count_problems(pipeline.run))
    if not problems:
        problems.extend(proof_problems(pipeline))
    for problem in problems:
        sys.stderr.write(problem + "\n")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
