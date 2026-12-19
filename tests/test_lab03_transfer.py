import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from lab03_transfer import cases, experiment, score, WORLDS


class TestTransfer(unittest.TestCase):
    def test_worlds(self):
        for world, expected in zip(WORLDS, ("9", "3")):
            rows = list(cases(world))
            self.assertEqual([x[-1] for x in rows], [expected]*3 + ["6", "Unknown", "Unknown"])
            self.assertEqual(rows[2][1].replace("In room A a brass", "In room B a brass"), rows[4][1])
            self.assertEqual(len(set(x[1] for x in rows)), 6)
        with self.assertRaises(ValueError):
            list(cases("other"))

    def test_parser(self):
        def check(text, arm="explain", end=True):
            return score(dict(text=text, terminated=end), "3", arm)
        for text in ("3 or 9", "3.", "Final: 3\nFinal: 3", "Final: 3\ncontinued", "3 + 0 = 3"):
            self.assertEqual(check(text)["outcome"], "unparsed")
        self.assertEqual(check("3", "direct", False)["outcome"], "truncated")
        self.assertEqual(check("9")["outcome"], "wrong_number")
        self.assertEqual(check("Unknown")["outcome"], "false_unknown")
        self.assertTrue(check("6-3=3\nFinal: 3")["format_ok"])
        self.assertFalse(check("6-3=3\nFinal: 3", "direct")["format_ok"])
        self.assertFalse(check("3")["format_ok"])
        self.assertEqual(score(dict(text="-1", terminated=True), "Unknown", "direct")["outcome"], "unsupported")

    def test_abstention_baseline(self):
        result = experiment("negative", lambda _: dict(text="Unknown", terminated=True))
        self.assertEqual(result["native_calls"], 12)
        self.assertEqual(result["outcomes"], {"false_unknown": 8, "correct": 4})
        self.assertFalse(result["admission"])
