import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from src.reporter.cli import main


class MainTests(unittest.TestCase):
    def test_a_malformed_amount_exits_two_with_a_message_and_no_traceback(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        source = root / "ledger.csv"
        source.write_text("1,north,fourty\n", encoding="utf-8")
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = main([str(source), "--out", str(root / "out")])

        self.assertEqual(2, code)
        self.assertEqual("", stdout.getvalue())
        self.assertIn("bad ledger", stderr.getvalue())
        self.assertNotIn("Traceback", stderr.getvalue())
