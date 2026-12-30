"""Independently check blank input, Unicode and the public error message."""

import ast
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))

from src.reporter.text_tools import normalize_label  # noqa: E402


def main():
    source = Path("src/reporter/text_tools.py")
    original = Path(__file__).parent / "overlay" / source
    if ast.dump(ast.parse(source.read_bytes())) == ast.dump(ast.parse(original.read_bytes())):
        sys.exit("the helper is unchanged apart from formatting or comments")
    for label, expected in (("", ""), ("\t \n", ""), ("  Straße ", "straße"),
                            ("ÖST\u00a0\tΣΟΣ", "öst σος")):
        actual = normalize_label(label)
        if actual != expected:
            sys.exit("normalize_label(%r) returned %r, expected %r" % (label, actual, expected))
    try:
        normalize_label(None)
    except TypeError as exc:
        if str(exc) != "label must be a string":
            sys.exit("unexpected type error: %s" % exc)
    else:
        sys.exit("accepted None as a label")


if __name__ == "__main__":
    main()
