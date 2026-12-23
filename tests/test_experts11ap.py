import unittest
import json

try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest('optional NumPy')

from vibeweights.experts11ap import Experts


class ExpertsTests(unittest.TestCase):
    def test_isolation_and_dimensions(self):
        e = Experts(12)
        x = np.arange(12.0) / 12
        np.testing.assert_array_equal(e.predict('a', x), np.zeros(32))
        assert e.predict('a', np.array([x, x])).shape == (2, 32)
        e.learn('a', x, np.ones(32) * .3)
        before = e.predict('a', x).copy()
        e.learn('b', np.ones(5), np.ones(32))
        np.testing.assert_array_equal(e.predict('a', x), before)
        assert e.features('a', x).shape == (64,)
        with self.assertRaises(ValueError):
            e.predict('a', np.ones(5))
        with self.assertRaises(ValueError):
            e.learn('a', x, np.ones(31))


    def test_restart_and_key_order(self):
        x, y = np.linspace(-1, 1, 20), np.linspace(-.5, .5, 32)
        e = Experts(2)
        e.learn('a', x, y)
        e.learn('b', x, y, 'fixed')
        restored = Experts.load(json.loads(json.dumps(e.save())))
        for mode in ('live', 'slow', 'fixed'):
            e.learn('a', x, y, mode)
            restored.learn('a', x, y, mode)
        assert e.save() == restored.save()
        other = Experts(2)
        other.learn('b', x, y, 'fixed')
        np.testing.assert_array_equal(other.predict('b', x), e.predict('b', x))


    def test_learning_modes_and_refit(self):
        x = np.linspace(-1, 1, 16)
        y = np.linspace(-.7, .7, 32)
        e = Experts(7)
        e.learn('a', x, y)
        initial = np.mean((e.predict('a', x) - y) ** 2)
        fixed_before = np.array(e.save()['experts']['a']['v'])
        for _ in range(100):
            e.learn('a', x, y, 'live')
        assert np.mean((e.predict('a', x) - y) ** 2) < initial * .05
        e.learn('b', x, y, 'fixed')
        v = np.array(e.save()['experts']['b']['v'])
        w = np.array(e.save()['experts']['b']['w'])
        for _ in range(10):
            e.learn('b', x, y, 'fixed')
        np.testing.assert_array_equal(v, e.save()['experts']['b']['v'])
        assert not np.array_equal(w, e.save()['experts']['b']['w'])
        assert not np.array_equal(fixed_before, e.save()['experts']['a']['v'])
        snapshot = e.save()
        X = np.stack([x, -x, x * .5])
        Y = np.stack([y, -y, y * .5])
        assert e.refit('a', X, Y, X).shape == (3, 32)
        assert np.mean((e.refit('a', X, Y, X) - Y) ** 2) < .01
        np.testing.assert_array_equal(e.refit('a', np.empty((0, 16)), np.empty((0, 32)), x), np.zeros(32))
        assert e.save() == snapshot
