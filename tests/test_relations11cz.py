"""Model-free checks for the PT11CZ relation probe."""
from collections import Counter
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import relations11cz as lab


class Relations(unittest.TestCase):
    def test_partition_and_minimal_pairs(self):
        rows = list(lab.cases())
        self.assertEqual(len(rows), 320)
        self.assertEqual(len({t for _, t, _ in rows}), 320)
        counts = Counter()
        for split, t, label in rows:
            self.assertRegex(t, r"^[A-Za-z]+( [A-Za-z]+)*$")
            self.assertLessEqual(len(t.split()), 32)
            counts[split, label] += 1
        for label in range(4):
            self.assertEqual(counts["train", label], 32)
            for split in ("theme", "wording", "reversal"):
                self.assertEqual(counts[split, label], 16)
        teach = {word for row in lab.TRAIN for word in row}
        test = {word for row in lab.TEST for word in row}
        self.assertTrue(teach.isdisjoint(test))
        for i in range(0, 320, 4):
            quartet = rows[i:i+4]
            self.assertEqual({y for _, _, y in quartet}, {0, 1, 2, 3})
            self.assertEqual(len({tuple(sorted(t.split())) for _, t, _ in quartet}), 1)

    def test_direction_and_negation_from_text(self):
        given = "If Jo sees Al then Al will run and if Jo greets Al then Al will not run Assume "
        for events, yes, no in (
            ("Jo sees Al and Al greets Jo", 0, 1),
            ("Al sees Jo and Jo greets Al", 1, 0),
            ("Al sees Jo and Al greets Jo", 2, 2),
            ("Jo sees Al and Jo greets Al", 3, 3),
        ):
            base = given + events + " Check whether Al will "
            self.assertEqual(lab.rule(base + "run"), yes)
            self.assertEqual(lab.rule(base + "not run"), no)
        self.assertEqual(lab.rule("Li sees Pat and Pat tells Li Suppose Li will swim "
                                  "whenever Pat tells Li and Li will not swim whenever "
                                  "Pat sees Li Test the claim that Li will swim"), 0)
        with self.assertRaises(ValueError):
            lab.rule(given)

    def test_comparison(self):
        def encode(texts):
            self.assertIsInstance(texts, list)
            self.assertTrue(all(isinstance(t, str) for t in texts))
            n = len(texts)
            # Deliberately perfect text features, an exact tie and five useless controls.
            return {"oracle": np.eye(4)[[lab.rule(t) for t in texts]],
                    "tie": np.zeros((n, 2)), **{str(i): np.ones((n, 3)) for i in range(5)}}

        result = lab.run(encode)
        self.assertEqual(result["data_sha256"],
                         "04e6606b390731f07ea929af2913ab0f9c7eb18b7e967dbe84f6a576fc3d8b51")
        self.assertEqual(result["rule"]["by_class"], [48] * 4)
        self.assertEqual(result["features"]["oracle"], result["rule"])
        self.assertEqual(result["features"]["tie"]["abstain"], 192)
        self.assertEqual(result["features"]["tie"]["wrong"], 0)
        self.assertEqual(result["ngrams"]["correct"], 48)
        self.assertLess(len(json.dumps(result, indent=2).encode()), 6000)
        self.assertEqual(result, lab.run(encode))

    def test_holdout_has_no_influence_on_fitting_or_neighbors(self):
        train = np.array([True] * 4 + [False] * 2)
        x = np.eye(4)[[0, 1, 2, 3, 2, 3]]
        before = x.copy()
        np.testing.assert_array_equal(lab._predict(x, train, np.arange(4)), [2, 3])
        np.testing.assert_array_equal(x, before)
        x[-1] = x[0]
        np.testing.assert_array_equal(lab._predict(x, train, np.arange(4)), [2, 0])
        local = lab._local(["abc", "xyz"], [True, False])
        self.assertEqual(local[1].sum(), 0)

    def test_harm(self):
        stats = lab._summary(np.array([0, 1, 2, 3, 4, 2]), np.array([3, 0, 1, 2, 0, 2]),
                             np.array(["theme"] * 6))
        self.assertEqual([stats[k] for k in ("correct", "wrong", "abstain", "unsupported")],
                         [1, 4, 1, 2])

    def test_invalid_inputs_and_bad_reference(self):
        for x in (np.zeros((2, 0)), np.ones((1, 4)), np.ones(2),
                  np.array([[1], [np.nan]]), np.array([["a"], ["b"]])):
            with self.assertRaises(ValueError):
                lab._predict(x, np.array([True, False]), np.array([0]))
        with patch.object(lab, "rule", return_value=0):
            with self.assertRaisesRegex(ValueError, "gold"):
                lab.run(lambda _: self.fail("encoder should not run"))


if __name__ == "__main__":
    unittest.main()
