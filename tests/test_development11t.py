"""Private state, prequential errors, and equal-budget counterfactual choices."""
from pathlib import Path
import sys
import unittest

try:
    import numpy as np
except ImportError:
    np = None


@unittest.skipIf(np is None, 'numpy unavailable')
class DevelopmentTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
        import trial_path11t
        cls.path = trial_path11t

    def test_expansion_follows_unanimous_error_and_preserves_prior(self):
        from vibeweights.hypotheses11t import observe, predict
        from vibeweights.course11r import Model
        xs = [(6, 5, 11, 1, 2, 13, 14), (3, 5, 11, -1, 2, 5, 9)]
        votes = np.full((2, 4, 2), .9)
        votes[1, 3, 0] = .1
        records = []
        self.assertEqual(observe(records, votes, xs, [(0, 1), (0, 0)], 2), (1, 1))
        m = Model(4)
        args = xs, [m], m, [], (np.zeros(7), np.ones(7)), records, 7
        old, extended = predict(*args, False), predict(*args, True)
        self.assertEqual(extended.shape, (2, 4, 2))
        np.testing.assert_array_equal(extended[:, :2], old)
        np.testing.assert_array_equal(extended, predict(*args, True))

    def test_consensus_requires_experts_outside_committee(self):
        from vibeweights.invent11t import select
        p = np.full((2, 3, 2, 2), .51)
        p[0, 2] = .49
        p[1] = .99
        self.assertEqual(select(p, [0, 1], 1), [1])

    def test_equal_budgets_and_private_rehearsal(self):
        from vibeweights.development11t import decide, options, mix
        from vibeweights.course11r import Model
        x = np.arange(224).reshape(32, 7)/224
        y = np.zeros((32, 2))
        data, past = (x, y), (-x, 1-y)
        for k in (0, 8, 16):
            self.assertEqual(mix(data, past, k)[1].sum(), 2*k)
        m = Model(12)
        before = m.state()
        for mode in self.path.MODES:
            if mode != 'adaptive':
                self.assertNotIn(mode[3:], options(mode))
            _, r = decide(mode, m, [m], data, past, data, [data, past], 7)
            self.assertEqual((r['branches'], r['updates'], r['slots']), (6, 22, 704))
            self.assertGreaterEqual(r['old_gain']+r['new_gain'], -1e-12)
            self.assertEqual(before, m.state())

    def test_resume_rejects_another_parent_or_damaged_state(self):
        from vibeweights.course11r import Model
        p = self.path
        saved = p.save(['a'], Model(7), p.empty(), [], set())
        with self.assertRaises(ValueError):
            p.load(['b'], saved)
        with self.assertRaises(ValueError):
            p.load(['a'], (saved[0]+' ', saved[1]))
        self.assertEqual(p.save(['a'], *p.load(['a'], saved)), saved)

    def test_withdrawal_rebuilds_question_history(self):
        from vibeweights.course11r import Model
        p = self.path
        models = [Model(i) for i in range(5)]
        norm = np.zeros(7), np.ones(7)
        args = 4, models, [], norm, 'line', p.materials(4, norm), 'adaptive'
        first = p.study(*args, stop=1)[2]
        dirty = p.study(*args, stop=2)[2]
        with self.assertRaises(ValueError):
            p.study(*args, start=dirty, omit=True, stop=3)
        corrected = p.study(*args, start=first, omit=True, stop=3)[2]
        self.assertEqual(corrected, p.study(*args, omit=True, stop=3)[2])
        self.assertNotEqual(corrected, p.study(*args, stop=3)[2])
