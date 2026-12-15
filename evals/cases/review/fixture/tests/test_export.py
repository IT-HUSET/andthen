import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.reporter.export import export_csv, write_report


class ExportCsvTests(unittest.TestCase):
    def test_writes_a_header_and_rows(self):
        rows = [{"id": "1", "label": "alpha", "amount": 3},
                {"id": "2", "label": "zeta", "amount": 5}]
        lines = export_csv(rows)
        self.assertEqual("id,label,amount", lines[0])
        self.assertCountEqual(["1,alpha,3", "2,zeta,5"], lines[1:])

    def test_exports_rows_in_order(self):
        rows = [{"id": "2", "label": "zeta", "amount": 5},
                {"id": "1", "label": "alpha", "amount": 3}]
        self.assertEqual(["id,label,amount", "2,zeta,5", "1,alpha,3"], export_csv(rows))


class WriteReportTests(unittest.TestCase):
    def test_writes_the_lines_under_the_root(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work) / "reports"
            path = write_report(root, "march-report.csv", ["id,label,amount"])
            self.assertEqual(root / "march-report.csv", path)
            self.assertEqual("id,label,amount\n", path.read_text(encoding="utf-8"))


class ExportJourneyTests(unittest.TestCase):
    def test_a_ledger_becomes_a_report(self):
        with tempfile.TemporaryDirectory() as root:
            run = subprocess.run(
                [sys.executable, "-m", "src.reporter", "examples/march.csv",
                 "--out", root, "--name", "march-report.csv"],
                capture_output=True, text=True, check=True,
            )
            report = Path(root) / "march-report.csv"
            self.assertEqual(report, Path(run.stdout.strip()))
            self.assertEqual("id,label,amount", report.read_text(encoding="utf-8").splitlines()[0])
