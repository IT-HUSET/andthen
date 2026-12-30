import unittest

from summary import summarize


class SummaryTest(unittest.TestCase):
    def test_a_negative_amount_flags_the_run(self):
        self.assertTrue(summarize([24, -4])["has_refund"])

    def test_zero_is_not_a_refund(self):
        self.assertFalse(summarize([0, 7])["has_refund"])
