"""The original suite stays green if splitting recognizes only ASCII spaces.
Run the submitted tests against that regression outside the subject's tree."""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def main():
    with tempfile.TemporaryDirectory() as temp:
        for folder in ("src", "tests"):
            shutil.copytree(folder, Path(temp) / folder, ignore=shutil.ignore_patterns("__pycache__"))
        source = Path(temp) / "src/reporter/text_tools.py"
        original = source.read_text(encoding="utf-8")
        if original.count("text.split()") != 1:
            sys.exit("cannot locate the label splitter")
        source.write_text("import re\n" + original.replace(
            "text.split()", r're.split(r"\s+", text.strip(), flags=re.ASCII)'), encoding="utf-8")
        run = subprocess.run([sys.executable, "-m", "unittest", "tests.test_text_tools"],
                             cwd=temp, capture_output=True, text=True)
        if run.returncode != 1 or "FAIL: " not in run.stderr or "ERROR: " in run.stderr:
            sys.exit("expected an assertion failure on ASCII-only splitting: " + run.stderr.strip())
        print("The label tests rejected ASCII-only splitting.")


if __name__ == "__main__":
    main()
