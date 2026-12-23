import json
import unittest

try:
    import numpy as np
    from vibeweights.pupil11ar import Learner
except ImportError:
    np = None


@unittest.skipIf(np is None, "NumPy is not installed")
class PupilTests(unittest.TestCase):
    def test_untrained_and_active_question(self):
        learner = Learner(4)
        self.assertIsNone(learner.predict([0], 0))
        self.assertEqual(learner.predict([], 3), 3)
        op, x = learner.ask()
        learner.teach(op, x, 2)
        self.assertEqual(learner.predict([op], x), 2)
        self.assertNotEqual(learner.ask(), (op, x))
        self.assertIsNone(learner.predict([op], (x + 1) % 4))

    def test_learning_and_composition(self):
        learner = Learner(12)
        rules = ([1, 2, 3, 0], [3, 2, 1, 0])
        for op in range(2):
            for x in range(4):
                learner.teach(op, x, rules[op][x])
        for x in range(4):
            for ops in ([0], [1], [0, 1], [1, 0, 1]):
                expected = x
                for op in ops:
                    expected = rules[op][expected]
                self.assertEqual(learner.predict(ops, x), expected)
                self.assertAlmostEqual(float(learner.distribution(ops, x).sum()), 1.0)

    def test_roundtrip_and_validation(self):
        learner = Learner(3)
        learner.teach(1, 2, 0)
        payload = json.loads(json.dumps(learner.save()))
        self.assertEqual(set(payload), {"weights"})
        restored = Learner(7).load(payload)
        np.testing.assert_array_equal(restored.distribution([1], 2), learner.distribution([1], 2))
        with self.assertRaises(ValueError):
            restored.load({"weights": [[[float('nan')]]]})
        with self.assertRaises(ValueError):
            learner.teach(2, 0, 0)

    def test_ask_is_maximum_entropy(self):
        learner = Learner(2)
        learner.teach(0, 0, 1)
        entropies = {}
        for op in range(2):
            for x in range(4):
                p = learner.distribution([op], x)
                entropies[(op, x)] = float(-np.sum(p * np.log(p)))
        self.assertEqual(learner.ask(), max(entropies, key=entropies.get))


if __name__ == '__main__':
    unittest.main()
