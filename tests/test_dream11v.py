"""Private learning must preserve individual abilities and evidence boundaries."""
import unittest
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from vibeweights.dream11v import distill, guard, invent, verified
    from vibeweights.synthesis11v import discover


@unittest.skipIf(np is None, 'optional NumPy')
class TestDream(unittest.TestCase):
    def test_equal_totals_cannot_cover_up_loss(self):
        class Predictor:
            def __init__(self, correct):
                self.correct = correct

            def inputs(self, x, history):
                return x, None

            def predict(self, x):
                return np.repeat(self.correct, 2).reshape(-1, 2)
        xy = np.zeros((4, 7)), np.ones((4, 2))
        a, b = Predictor([1, 1, 0, 0]), Predictor([0, 0, 1, 1])
        records = [dict(cue=xy, ordinary=xy, rare=xy)]
        self.assertTrue(guard(a, [a], records)['accepted'])
        result = guard(b, [a], records)
        self.assertFalse(result['accepted'])
        self.assertEqual((result['lost'], result['gained']), (3, 3))

    def test_incomplete_or_soft_labels_are_not_answers(self):
        plan = dict(pairs=[(1, 2)])
        for labels in ([[1, 0]], [[.9, 0], [1, 0]], [[1, 0]]*3):
            with self.assertRaises(ValueError):
                verified(plan, labels)
        y = verified(plan, [[1, 0], [1, 0]])
        target = distill(y, np.asarray([[.9, .8], [.8, .1]]))
        np.testing.assert_array_equal(target[0], y[0])
        np.testing.assert_allclose(target[1], [.94, .03])

    def test_one_field_unique_and_reserved(self):
        x = (7, 5, 6, 1, 4, 12, 16)
        pairs, _ = invent('held', [x], lambda a: a != x)
        self.assertEqual(len({a for pair in pairs for a in pair} | {x}), 129)
        for a, b in pairs:
            self.assertEqual(sum(m != n for m, n in zip(a, b)), 1)

    def test_synthesis_on_unrelated_columns(self):
        rng = np.random.default_rng(42)
        x = rng.normal(size=(90, 4))
        d = np.maximum(0, x[:, 2]-x[:, 0])
        y = np.column_stack((x[:, 1]+d, 3*d))
        found = discover((x[:60], y[:60]), (x[60:], y[60:]))
        self.assertEqual(found['feature'], ('positive', 2, 0))
        self.assertEqual(found['validation'], 0)
