"""Private growth, evidence integrity and replay."""
import unittest
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from vibeweights.neural11q import Network
    from vibeweights.growth11x import Repertoire
    from vibeweights.inquiry11x import choose, questions


@unittest.skipIf(np is None, 'optional NumPy')
class TestGrowth(unittest.TestCase):
    def test_unavailable_evidence_and_unanimous_error(self):
        self.assertEqual(choose(np.empty((0, 3)), []), (None, None))
        for bad in ([.7], [None]):
            with self.assertRaises((ValueError, TypeError)):
                choose(np.array([[.2, .8]]), bad)
        p = np.array([[.1, .2, .3]]*4)
        self.assertTrue(choose(p, [1]*4)[1])
        self.assertFalse(choose(p, [0]*4)[1])
        self.assertFalse(choose(np.column_stack((p, np.ones(4))), [1]*4)[1])

    def test_questions_are_registered_without_answers(self):
        x = np.arange(7*128, dtype=float).reshape(128, 7)
        net = Network(7, 1, 4)
        before = net.state()
        for mode in ('distance', 'challenge', 'random'):
            ids, p, count = questions(x, net.predict, 123, mode)
            self.assertEqual(len(set(ids)), 12)
            self.assertEqual(ids, questions(x, net.predict, 123, mode)[0])
            self.assertLessEqual(count, 6)
            np.testing.assert_array_equal(p, net.predict(x))
        self.assertEqual(before, net.state())

    def test_append_index_and_cold_restore(self):
        rng = np.random.default_rng(42)
        x = rng.normal(size=(128, 7))
        y = (rng.random((128, 2)) > .5).astype(float)
        net = Network(7, 1, 1, width=8)
        before = net.state()
        bank = Repertoire(net)
        options = bank.candidates(x, y, 0, [123, 4])
        for pick, kind in enumerate(('practice', 'output', 'private', 'expert')):
            n = 2+pick
            incumbent = bank.predict(x)
            predicted = bank.offer(x, options)
            forced = np.ones_like(predicted)
            forced[:, n+pick] = 0.
            index, action = bank.admit(forced, np.zeros(len(x)), options)
            self.assertEqual((index, action), (n, kind))
            actual = bank.predict(x)
            np.testing.assert_array_equal(incumbent, actual[:, :n])
            np.testing.assert_array_equal(predicted[:, n+pick], actual[:, index])
        restored = Repertoire.restore(net, bank.state())
        np.testing.assert_array_equal(restored.predict(x), bank.predict(x))
        self.assertEqual(restored.bytes(), bank.bytes())
        self.assertEqual(net.state(), before)
        with self.assertRaises(ValueError):
            Repertoire.restore(net, [dict(kind='practice', parent=2, weight=[1., 0.])])
