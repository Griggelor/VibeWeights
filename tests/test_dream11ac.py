import unittest
try:
    import numpy as np
except ImportError:
    np = None
else:
    import json
    from vibeweights.dream11ac import propose, forward, losses, select
    from vibeweights.development11ab import predict


@unittest.skipIf(np is None, "optional NumPy")
class DreamTest(unittest.TestCase):
    def test_shared_representation_is_replayable_and_preserves_originals(self):
        rng = np.random.default_rng(42)
        x = rng.normal(size=(80, 10))
        h = rng.normal(size=(80, 4))
        paths = [dict(kind='patch', column=7, low=-.2, high=.3, source=0, complement=False),
                 dict(kind='patch', column=8, low=-.5, high=None, source=2, complement=False),
                 dict(kind='patch', column=9, low=0., high=None, source=3, complement=True)]
        frozen = json.dumps(paths, sort_keys=True)
        old = predict(h, x, paths)[1]
        plan = propose(h, x, paths)
        assert len(set(plan['pair'])) == 2
        candidate = forward(h, x, paths, plan)
        assert candidate.shape == old.shape
        assert np.isfinite(candidate).all()
        assert np.array_equal(candidate, forward(h, x, json.loads(frozen), json.loads(json.dumps(plan))))
        assert json.dumps(paths, sort_keys=True) == frozen
        # An unmerged downstream route must consume the replacement, not its cold source.
        if 2 not in plan['pair'] and 1 in plan['pair']:
            assert not np.array_equal(candidate[:, 4], old[:, 4])


    def test_sensitive_probe_and_loss_accounting(self):
        old = np.array([.9, .8, .1, .1])
        new = np.array([.1, .7, .9, .2])
        y = np.array([1, 0, 0, 1])
        selected = select(old, new, np.array([3, 2, 1, 0]), n=2)
        assert selected == {'sensitive': [0, 2], 'random': [3, 2]}
        lost, gain = losses(old, new, y)
        assert lost.tolist() == [True, False, True, False]
        assert gain.tolist() == [False, False, False, False]
        json.dumps(selected)


if __name__ == '__main__':
    unittest.main()
