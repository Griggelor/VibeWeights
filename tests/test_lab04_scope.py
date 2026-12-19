import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from lab04_scope import questions, experiment, WORLDS


class TestScope(unittest.TestCase):
    def test_pairing(self):
        for world, targets in zip(WORLDS, (("6", "10"), ("2", "4"))):
            q = list(questions(world, "fresh"))
            self.assertEqual([x[-1] for x in q],
                             [targets[0], "Unknown", "Unknown", targets[1], "Unknown", "7"])
            for index in (0, 3):
                a, b = q[index][2], q[index+1][2]
                self.assertEqual(len(a), len(b))
                self.assertEqual([(x, y) for x, y in zip(a, b) if x != y],
                                 [("C", "D") if index == 0 else ("D", "C")])

    def test_controls(self):
        for world in WORLDS:
            r = experiment(world, "fresh", lambda _: dict(text="No evidence.\nFinal: Unknown", terminated=True))
            self.assertEqual(sum(x["strict"] for x in r["rows"]), 3)
            self.assertFalse(any(x["strict"] for x in r["rows"] if x["case"].endswith("local")))
            self.assertFalse(r["admission"])

    def test_preserve_aborts(self):
        for world in WORLDS:
            r = experiment(world, "extend", lambda _: dict(text="Final: 3", terminated=False))
            self.assertEqual(r["native_calls"], 5)
            self.assertTrue(all(x["outcome"] == "truncated" and not x["strict"] for x in r["rows"]))
