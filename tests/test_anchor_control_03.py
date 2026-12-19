import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from anchor_control_03 import experiment


class TestAnchor(unittest.TestCase):
    def test_control(self):
        rows = experiment(lambda _: dict(terminated=True, text="Five"))["rows"]
        self.assertEqual(len(set(x["prompt"] for x in rows)), 12)
        self.assertFalse(any(x["strict"] for x in rows))
        self.assertEqual(sum(x["spelled"] for x in rows), 3)
        self.assertEqual(rows[0]["prompt"], "Write the sum of two and three as a digit. Return just one word or digit.")
        aborted = experiment(lambda _: dict(terminated=False, text="5"))
        self.assertFalse(any(x["strict"] for x in aborted["rows"]))
