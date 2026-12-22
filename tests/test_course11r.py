"""Integration contracts for private growth, replay, and delayed decisions."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
try:
    import numpy as np
    from trial_source11r import play
    from trial_growth11r import distributed
    from vibeweights.course11r import Model, advance, inputs, load, save, schedule, widen
except ImportError as exc:
    if exc.name != 'numpy':
        raise
    np = None


@unittest.skipIf(np is None, 'NumPy is not installed')
class CourseTests(unittest.TestCase):
    def test_matched_schedule_for_every_growth_count(self):
        for count in range(21):
            self.assertEqual(len(distributed(count)), count)
            self.assertTrue(distributed(count) <= set(range(20)))

    def test_widen_preserves_learned_function_and_moments(self):
        x = np.random.default_rng(1).normal(size=(32, 7))
        y = (x[:, :2] >= 0).astype(float)
        m = Model(1, width=5)
        m.train(x, y, y, pair=1.)
        grown = widen(m, 3)
        self.assertEqual(grown.step, m.step)
        np.testing.assert_array_equal(grown.m['w2'][:5, :5], m.m['w2'])
        np.testing.assert_array_equal(grown.v['w1'][:, :5], m.v['w1'])
        np.testing.assert_allclose(m.predict(x), grown.predict(x), atol=1e-14)
        grown.train(x, y, y, pair=1.)
        self.assertTrue(np.any(grown.params['wc'][5:] != 0))

    def test_removal_follows_real_exposures(self):
        # Replay replaces some initial slots. Eight appearances across
        # teaching and replay can be the correct number to remove.
        for seed, pair, expected in ((3513, 626, 6), (3523, 924, 4)):
            total = 0
            for phase in range(20):
                def ids(omit):
                    return np.concatenate([v for _, v in schedule(seed, phase, True, omit)])
                a, b = ids(None), ids(pair)
                np.testing.assert_array_equal(b, a[a//2 != pair])
                self.assertEqual(len(a), 4096)
                if phase == 1:
                    self.assertEqual(len(a)-len(b), expected)
                total += len(a)-len(b)
            self.assertEqual(total, 8)

    def test_foreign_history_and_altered_payload(self):
        m = Model(11)
        blob, seal = save(m, ['origin', 7])
        self.assertEqual(m.state(), load(blob, seal, ['origin', 7]).state())
        with self.assertRaises(ValueError):
            load(blob, seal, ['other', 7])
        with self.assertRaises(ValueError):
            load(blob+' ', seal, ['origin', 7])

    def test_same_teacher_budget_and_unseen_future(self):
        y = np.zeros((2048, 2))
        x = np.random.default_rng(3).normal(size=(2048, 7))
        other = x.copy()
        other[1024:] *= -1
        a, counts = advance(Model(3), 'pair', 3, 0, (x, y, y))
        b, used = advance(Model(3), 'replay', 3, 0, (other, y, y))
        self.assertEqual((counts, used), (4096, 4096))
        self.assertEqual(a.state(), b.state())

    def test_no_current_teacher_or_host_metadata_in_pick(self):
        forecasts = [[(.2, .8), (.9, .8)]]*16
        events = [(None, (0, 1), (0, 1), False, 'classic')]*16
        changed = events[:-1]+[(None, (1, 1), (1, 1), True, 'plus')]
        a = play('learned', events, forecasts, [0, 1])[1]
        b = play('learned', changed, forecasts, [0, 1])[1]
        self.assertEqual([r[1] for r in a], [r[1] for r in b])
        start, prefix, _ = play('learned', events, forecasts, [0, 1], stop=6)
        self.assertEqual(prefix+play('learned', events, forecasts, [0, 1], start=start)[1], a)

    def test_centering_removes_absolute_shift_only_in_fixed_control(self):
        x = np.array([[8., 4, 10, 1, 5, 6, 14]])
        shifted = x+np.array([6, 6, 6, 0, 0, 6, 6])
        norm = (np.zeros(7), np.ones(7))
        np.testing.assert_allclose(inputs(x, norm, True), inputs(shifted, norm, True))
        self.assertFalse(np.array_equal(inputs(x, norm), inputs(shifted, norm)))


if __name__ == '__main__':
    unittest.main()
