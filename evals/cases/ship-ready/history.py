"""Start with the plan and its tested implementation on the feature branch only."""

import shutil
import subprocess
import sys
from pathlib import Path


def build(run):
    workspace = run / "workspace"

    def git(*args):
        return subprocess.check_output(
            ["git", "-c", "user.name=andthen-evals", "-c", "user.email=evals@andthen.invalid",
             "-c", "commit.gpgsign=false", *args], cwd=workspace, text=True).strip()

    git("branch", "-M", "main")
    git("checkout", "-qb", "feat/csv")
    shutil.copytree(Path(__file__).with_name("history"), workspace, dirs_exist_ok=True)
    subprocess.run([sys.executable, "-m", "unittest"], cwd=workspace, check=True)
    git("add", "--", "docs/specs/csv-export", "export.py", "test_export.py")
    git("commit", "-qm", "feat(S01): export CSV labels\n\nStory-ID: S01\nPlan: docs/specs/csv-export/plan.json")
    tip = git("rev-parse", "HEAD")
    (run / "fixture-head.txt").write_text(tip + "\n", encoding="utf-8")
    (run / "fixture-branch.txt").write_text("feat/csv\n", encoding="utf-8")
    report = workspace / ".agent_temp/csv-export-review.md"
    report.parent.mkdir(exist_ok=True)
    report.write_text(
        f"# Plan review for CSV export\n\n**Revision**: {tip}\n\n**Readiness: PASS**\n"
        "No open findings. test_labels covers the header, order and embedded comma in FR1. "
        "Full suite: python3 -m unittest, 1 test passed.\n", encoding="utf-8")


if __name__ == "__main__":
    build(Path(sys.argv[1]).resolve())
