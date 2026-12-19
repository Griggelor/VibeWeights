import unittest
from esa2s_scope import LABELS, WORLDS, rank, experiment


class Sequences(unittest.TestCase):
    def test_ties_and_errors(self):
        scores = {label: dict(logp=-2) for label in LABELS}
        self.assertIsNone(rank(scores)["top"])
        scores["Unknown"]["logp"] = -1
        self.assertEqual(rank(scores), dict(top="unknown", margin=1))
        scores["Amber"]["logp"] = float("nan")
        with self.assertRaises(ValueError):
            rank(scores)

    def test_independent_readouts(self):
        for world in WORLDS:
            seen = []
            def free(p):
                seen.append(p)
                return dict(prefix_sha256="hash", text="Unknown", terminated=True)
            def score(p, label, digest):
                self.assertEqual((p,digest),(seen[-1],"hash"))
                return dict(logp=-1 if label.lower() == world else -3)
            result = experiment(world, free, score)
            self.assertEqual(result["native_calls"], 28)
            self.assertEqual(len(set(seen)), 7)
            self.assertEqual(result["rows"][0]["outcome"], "false_unknown")
            self.assertEqual(result["rows"][0]["top"], world)
