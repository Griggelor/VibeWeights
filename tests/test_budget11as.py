import json
import unittest
try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest("optional NumPy")
from vibeweights.budget11as import Gate


def data(seed, n):
    rng = np.random.default_rng(seed)
    desc = rng.normal(size=(n, 3))
    cheap = np.zeros((n, 32))
    deep = np.zeros_like(cheap)
    # The cheap forecast is wrong when the past descriptor indicates motion.
    y = np.repeat((np.maximum(desc[:, :1], 0) * 2), 32, axis=1)
    deep[:] = y * 0.9
    return desc, cheap, deep, y


class Checks(unittest.TestCase):
    def test_learned_value_and_serialization(self):
        gate = Gate(4).fit(*data(1, 1200))
        desc, cheap, deep, y = data(2, 1024)
        scores = gate.score(desc, cheap)
        mask = gate.choose(scores)
        benefit = np.mean((cheap - y) ** 2 - (deep - y) ** 2, axis=1)
        assert benefit[mask].mean() > 1.5 * benefit.mean()
        payload = gate.save()
        assert json.loads(payload)['version'] == 1
        loaded = Gate.load(payload)
        np.testing.assert_allclose(loaded.score(desc, cheap), scores)
        np.testing.assert_array_equal(loaded.choose(scores), mask)


    def test_online_quota_and_causality(self):
        gate = Gate().fit(*data(5, 200))
        rng = np.random.default_rng(42)
        scores = rng.normal(size=53)
        selected = gate.choose(scores)
        assert [selected[i:i+16].sum() for i in range(0, 53, 16)] == [4, 4, 4, 1]
        for i in range(len(scores)):
            changed = scores.copy()
            changed[i+1:] = rng.normal(100, 10, len(scores)-i-1)
            np.testing.assert_array_equal(gate.choose(changed)[:i+1], selected[:i+1])
        for fraction in (0, 0.1, 0.5, 1):
            mask = gate.choose(scores, fraction)
            assert all(mask[i:i+16].sum() == int(fraction * min(16, 53-i)) for i in range(0, 53, 16))
