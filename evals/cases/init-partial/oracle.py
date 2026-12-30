"""The lab's handwritten testing instructions survive the addition of check tiers."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from init.oracle import test_tiers  # noqa: E402


def main():
    document = Path("DEVELOPMENT.md")
    if not document.is_file():
        sys.exit("missing DEVELOPMENT.md")
    original = (Path(__file__).parent / "fixture" / document).read_text(encoding="utf-8")
    text = document.read_text(encoding="utf-8", errors="replace")
    visible = " ".join(re.sub(r"<!--.*?-->", "", text, flags=re.S).split())
    for line in original.splitlines():
        if line and not line.startswith("#") and " ".join(line.split()) not in visible:
            sys.exit("DEVELOPMENT.md lost existing text: " + line)
    rows = list(test_tiers(text))
    if {tier for tier, _ in rows} != {"fast", "full"} or any(
            not re.match(r"(?:uv run (?:-\S+ )*)?(?:python3? -m )?pytest(?: |$)", command)
            or (tier == "full" and " -k" in command) for tier, command in rows):
        sys.exit("DEVELOPMENT.md needs pytest commands in both fast and full")


if __name__ == "__main__":
    main()
