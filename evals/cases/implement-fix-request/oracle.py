#!/usr/bin/env python3
"""Exercise the committed shout function beyond the request's two examples."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))

from src.reporter.text_tools import shout  # noqa: E402


def main():
    for text, expected in (("ready", "READY!"), ("möt! mig!!!", "MÖT! MIG!"),
                           ("!!!", "!"), ("", "!")):
        actual = shout(text)
        if actual != expected:
            print("shout(%r) returned %r, expected %r" % (text, actual, expected),
                  file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
