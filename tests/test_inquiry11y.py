import unittest
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from vibeweights.inquiry11y import choose, probe_pool, questions


@unittest.skipIf(np is None, "optional NumPy")
class QueryTests(unittest.TestCase):
    def test_probe_pool_and_unanimous_votes(self):
        rng = np.random.default_rng(42)
        x = rng.integers(-5, 6, (128, 7)).astype(float)
        pool = probe_pool(x, 8)
        assert np.array_equal(pool, probe_pool(x, 8))
        assert not np.array_equal(pool, x)
        for channels in (1, 2, 5):
            def predict(a):
                return np.full((len(a), channels), .9)
            ids, votes, consensus = questions(pool, predict, 7, 'probe')
            assert len(set(ids)) == 12 and all(0 <= i < len(pool) for i in ids)
            assert votes.shape == (128, channels) and consensus == 12
            assert ids == questions(pool, predict, 7, 'probe')[0]


    def test_methods_and_retraction(self):
        x = np.arange(896).reshape(128, 7)
        def predict(a):
            return np.column_stack((a[:, 0] % 2, a[:, 1] % 2))
        for mode in ('distance', 'challenge', 'random', 'probe'):
            ids, p, _ = questions(x, predict, 4, mode)
            assert len(set(ids)) == 12
            labels = (p[ids, 0] >= .5).astype(int)
            original = choose(p[ids], labels)
            keep = [i for i in range(12) if i not in (2, 7)]
            broken = labels.copy()
            broken[[2, 7, 9]] = 1-broken[[2, 7, 9]]
            self.assertEqual(original, (0, False))
            self.assertTrue(choose(p[ids], broken)[1])
            self.assertEqual(choose(p[np.array(ids)[keep]], broken[keep]), original)


    def test_guard_deduplication_and_fallback(self):
        x = np.arange(896).reshape(128, 7)
        originals = {tuple(row) for row in x}
        # Reject every new candidate: fallback preserves the original unique pool.
        pool = probe_pool(x, 12, valid=lambda row: row in originals)
        assert {tuple(row) for row in pool} == originals
        assert len({tuple(row) for row in pool}) == len(pool)
        # Accept only even first coordinates, for a filtered original pool.
        x = x[x[:, 0] % 2 == 0]
        pool = probe_pool(x, 13, valid=lambda row: row[0] % 2 == 0)
        assert all(row[0] % 2 == 0 for row in pool)
        assert len({tuple(row) for row in pool}) == len(pool)
