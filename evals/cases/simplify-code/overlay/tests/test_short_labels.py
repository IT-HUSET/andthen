import unittest

from src.reporter.text_tools import normalize_label


class ShortLabelTests(unittest.TestCase):
    def test_empty_label(self):
        self.assertEqual("", normalize_label(""))

    def test_single_word(self):
        self.assertEqual("march", normalize_label(" March "))
