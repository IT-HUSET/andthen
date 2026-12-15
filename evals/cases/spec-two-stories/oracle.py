#!/usr/bin/env python3
"""Check the ledger-hygiene breakdown and every story's FIS."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import story_state  # noqa: E402

if __name__ == "__main__":
    sys.exit(story_state.authored_bundle(Path("docs/specs/ledger-hygiene/plan.json"), 2))
