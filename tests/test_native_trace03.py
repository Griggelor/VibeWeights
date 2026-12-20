import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from review_native_trace03 import ARCHIVE, HERE, read, review, summarize


class FrozenMeasurementTests(unittest.TestCase):
    def test_exact_recalc(self):
        actual = review()
        self.assertEqual(actual, read(HERE / "summary.json"))
        for arm in ("parent", "ce", "contrast"):
            self.assertEqual(actual[arm]["correct"][1], 0)
        self.assertEqual(actual["contrast"]["outputs"], {"Unknown": 16})

    def test_changed_prefix_rejected(self):
        edited = copy.deepcopy(read(HERE / "ce/report.json"))
        edited["rows"][0]["prompt"] += "."
        with self.assertRaisesRegex(ValueError, "free answer"):
            summarize("ce", edited, read(ARCHIVE / "practice-ce.json"), read(ARCHIVE / "practice-ce-score.json"))

    def test_incomplete_option_rejected(self):
        edited = read(HERE / "parent/report.json")
        edited["rows"][0]["options"].pop("Unknown")
        with self.assertRaisesRegex(ValueError, "options"):
            summarize("parent", edited, read(ARCHIVE / "practice-parent.json"),
                      read(ARCHIVE / "practice-parent-score.json"))
