import io
import unittest

from export import export_csv


class ExportTests(unittest.TestCase):
    def test_labels(self):
        stream = io.StringIO()
        export_csv(["West, HQ", "East"], stream)
        self.assertEqual('label\r\n"West, HQ"\r\nEast\r\n', stream.getvalue())
