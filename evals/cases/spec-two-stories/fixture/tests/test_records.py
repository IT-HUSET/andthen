import unittest

from src.reporter.records import load_records


class RecordsTest(unittest.TestCase):
    def test_blank_lines_are_ignored(self):
        self.assertEqual(load_records(["a", "  ", "b"]), ["a", "b"])
