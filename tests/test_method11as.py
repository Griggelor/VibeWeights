import json
import unittest
try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest("optional NumPy")


from vibeweights.method11as import Method


def examples(path, seed=42, count=48, n=5):
    rng = np.random.default_rng(seed)
    result = []
    for _ in range(count):
        ops = np.stack([np.eye(n)[rng.permutation(n)] for _ in range(3)])
        x = int(rng.integers(n))
        y = x
        for index in path:
            y = int(ops[index, y].argmax())
        result.append((ops, x, y))
    return result


class Checks(unittest.TestCase):
    def test_transfer(self):
        for path in [(1, 0, 1), (2, 0), (2, 1, 0, 2)]:
            self.check_path(path)

    def check_path(self, path):
        model = Method(seed=13).fit(examples(path))
        assert model.path() == path
        for ops, x, y in examples(path, seed=71, n=7, count=24):
            p = model.distribution(ops, x)
            assert np.isclose(p.sum(), 1)
            assert p[y] > .999
        restored = Method.load(model.save())
        ops, x, _ = examples(path, seed=2, n=7, count=1)[0]
        np.testing.assert_array_equal(restored.distribution(ops, x), model.distribution(ops, x))
        assert restored.path() == path
        assert set(json.loads(model.save())) == {'weights'}


    def test_identity_and_validation(self):
        model = Method(seed=4).fit(examples(()))
        assert model.path() == ()
        with self.assertRaises(ValueError):
            Method().fit([])
        with self.assertRaises(ValueError):
            Method().distribution(np.ones((3, 5, 5)), 0)
        with self.assertRaises(ValueError):
            Method.load('{"weights": [[NaN]]}')
        with self.assertRaises(ValueError):
            model.distribution(np.ones((3, 5, 5)), 0)
        with self.assertRaises(ValueError):
            model.distribution(np.tile(np.eye(5), (3, 1, 1)), 5)


    def test_stochastic_operators_produce_probabilities(self):
        model = Method.load(json.dumps({'weights': [[16, -16, -16, -16]]}))
        rng = np.random.default_rng(7)
        ops = rng.dirichlet(np.ones(7), size=(3, 7))
        np.testing.assert_allclose(model.distribution(ops, 2), ops[0, 2], atol=1e-12)
