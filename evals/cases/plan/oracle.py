#!/usr/bin/env python3
"""Only FR1 belongs in this release."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import story_state  # noqa: E402

if __name__ == "__main__":
    sys.exit(story_state.authored_bundle(Path("docs/specs/amount-filter/plan.json"), 1, exact=True))
