"""Independent synthetic checks for invention and learned question value."""
import json
import math
import unittest

from vibeweights.curiosity11q import Value, invent


class InventionTests(unittest.TestCase):
    def test_novel_legal_reproducible_and_eligible(self):
        examples = [(3, 25, 10, 1, 8, 15, 20), (20, 7, 4, -1, 2, 5, 6)]
        eligible = lambda x: (sum(x) % 3) == 0
        xs, attempts = invent(81, examples, count=100, eligible=eligible)
        self.assertEqual((xs, attempts), invent(81, examples, 100, eligible))
        self.assertEqual(len(xs), 100)
        self.assertEqual(len(set(xs)), 100)
        self.assertGreaterEqual(attempts, len(xs))
        for x in xs:
            self.assertNotIn(x, examples)
            self.assertTrue(eligible(x))
            self.assertIn(x[3], (-1, 1))
            self.assertTrue(1 <= x[4] <= 8)
            self.assertTrue(all(3 <= x[i] <= 25 for i in (0, 1, 2, 5, 6)))

    def test_empty_and_restricted_partitions(self):
        self.assertEqual(invent(0, [], 0), ([], 0))
        self.assertEqual(invent(0, [], 3, lambda x: False), ([], 300))
        xs, attempts = invent(0, [], 4)
        self.assertEqual(len(xs), 4)
        self.assertGreaterEqual(attempts, 4)
        with self.assertRaises(ValueError):
            invent(0, [(3, 3, 3, 0, 1, 3, 3)])


class ValueTests(unittest.TestCase):
    def test_features_use_weighted_disagreement_and_are_bounded(self):
        model = Value()
        x = (3, 25, 10, 1, 8, 15, 20)
        f = model.features(x, [0, 1], [1, 1])
        self.assertEqual(f[1], 1)
        self.assertEqual(model.features(x, [1, 1], [1, 3])[1], 0)
        self.assertAlmostEqual(model.features(x, [0, 1], [1, 3])[1], .75)
        self.assertTrue(all(math.isfinite(v) and abs(v) <= 1 for v in f))
        self.assertEqual(f, model.features(x, [0, 1], [1e308, 1e308]))
        for votes, weights in (([], []), ([0], [0]), ([2], [1]), ([1], [float('nan')])):
            with self.assertRaises(ValueError):
                model.features(x, votes, weights)

    def test_feedback_learns_context_beyond_disagreement(self):
        model = Value()
        high = model.features((25, 10, 10, 1, 4, 10, 10), [0, 1], [1, 1])
        low = model.features((3, 10, 10, 1, 4, 10, 10), [0, 1], [1, 1])
        self.assertAlmostEqual(model.estimate(high), model.estimate(low))
        for _ in range(50):
            model.observe(high, .8)
            model.observe(low, -.8)
        self.assertGreater(model.estimate(high), .7)
        self.assertLess(model.estimate(low), -.7)

    def test_state_roundtrip_and_resume(self):
        model = Value()
        f = model.features((4, 5, 6, -1, 2, 7, 8), [0, 1], [.2, .8])
        model.observe(f, .7)
        snapshot = json.loads(json.dumps(model.state(), allow_nan=False))
        restored = Value.restore(snapshot)
        self.assertEqual(model.estimate(f), restored.estimate(f))
        model.observe(f, -.4)
        restored.observe(f, -.4)
        self.assertEqual(model.state(), restored.state())
        snapshot['coefficients'][0] = 100
        self.assertNotEqual(snapshot, restored.state())
        with self.assertRaises(ValueError):
            model.observe(f, float('nan'))
        with self.assertRaises(ValueError):
            Value.restore({'version': 1})


if __name__ == '__main__':
    unittest.main()
