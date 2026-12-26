import unittest

import numpy as np

from relay11br import partition, restart, summary
from vibeweights import relay11br as api


class Relay(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(2026)

    def test_constant_intercept_and_known_shrinkage(self):
        for d in (1, 3):
            x = np.zeros((2, d))
            x[:, 0] = (-1, 1)
            w, b = api.affine(x, np.array([[-3., 4.], [9., 4.]]))
            np.testing.assert_allclose(w[0], [1., 0.])
            np.testing.assert_allclose(b, [3., 4.])

    def test_fold_is_logit_teaching_on_unseen_items(self):
        for n in (30, 70):
            x = self.rng.normal(size=(n, 48))
            h = np.tanh(self.rng.normal(size=(n, 80)))
            c = self.rng.normal(size=(80, 10))
            d = self.rng.normal(size=10)
            other = self.rng.normal(size=(17, 48))
            fitted = api.folded(x, h, (c, d))
            expected = api.affine(x, h @ c + d)
            np.testing.assert_allclose(api.apply(fitted, other), api.apply(expected, other), atol=1e-10)
            wrong = api.folded(x, h[::-1], (c, d))
            self.assertGreater(np.linalg.norm(api.apply(wrong, other)-api.apply(expected, other)), 1)

    def test_low_rank_relay_pair_permutation_and_isolation(self):
        x = self.rng.normal(size=(40, 480))
        z = self.rng.normal(size=(40, 80))
        c = self.rng.normal(size=(80, 10))
        d = self.rng.normal(size=10)
        relay = api.compress(x, z, (c, d))
        self.assertEqual(relay[0].shape, (480, 16))
        reverse = api.compress(x[::-1], z[::-1], (c, d))
        test = self.rng.normal(size=(20, 480))
        original = api.apply(relay, test)
        c.fill(0)
        d.fill(0)
        z.fill(0)
        np.testing.assert_array_equal(api.apply(relay, test), original)
        np.testing.assert_allclose(api.apply(reverse, test), original, atol=1e-9)
        base = np.zeros((480, 10)), np.zeros(10)
        gate = np.eye(480, 1), np.zeros(1)
        params = dict(base=(), labels=base, local200=base, logits=base, soft=base, linear=base,
                      relay=relay, swap=reverse, uninformed=relay)
        output, active = restart(base, gate, params, test, {})['relay']
        np.testing.assert_array_equal(active, test[:, 0] > 0)
        self.assertTrue(active.any() and not active.all())
        np.testing.assert_allclose(output[active], original[active], atol=1e-10)
        np.testing.assert_array_equal(output[~active], 0.)

    def test_invalid_or_overlapping_sources(self):
        with self.assertRaises(ValueError):
            partition(np.zeros((6, 10, 50, 480), dtype=np.uint8), 0, 50)
        with self.assertRaises(ValueError):
            summary([], 100)
        with self.assertRaises(ValueError):
            api.affine(np.zeros((20, 4)), np.full((20, 2), np.nan))
        with self.assertRaises(ValueError):
            api.compress(np.zeros((16, 480)), np.zeros((16, 80)), (None, None))

    def test_target_and_source_disjoint_boundaries(self):
        x = np.broadcast_to(np.arange(3000).reshape(6, 10, 50, 1), (6, 10, 50, 480))
        for n in (50, 100):
            pieces = partition(x, 2, n)
            self.assertEqual([len(a) for a, _ in pieces], [1500, 250, 200, n, 200, 500])
            for i, (start, end) in enumerate([(0, 30), (30, 35), (0, 20), (20, 20+n//10),
                                               (30, 50), (40, 50)]):
                numbers = pieces[i][0][:, 0]
                self.assertEqual(set(numbers % 50), set(range(start, end)))
                self.assertTrue(np.all((numbers//500 == 2) == (i in (2, 3, 4))))

    def test_strict_utility_and_damage_limits(self):
        from relay11br import ARMS
        rows = []
        for i in range(18):
            scores = {}
            for name in (*ARMS, 'external', 'external_gated'):
                hits = {'base': 100, 'relay': 135, 'external': 150}.get(name, 120)
                scores[name] = dict(target=dict(correct=hits, gained=hits-100, lost=0, active=200),
                                    old=dict(correct=480, gained=0, lost=2, active=2))
            rows.append(dict(scores=scores, seed=31800+i, voice=i//3, n=50, cpu_ns={}))
        self.assertTrue(summary(rows, 50)['passed'])
        rows[0]['scores']['relay']['old']['lost'] += 1
        self.assertFalse(summary(rows, 50)['passed'])
        rows[0]['scores']['relay']['old']['lost'] -= 1
        for row in rows:
            row['scores']['logits']['target']['correct'] = 135
        self.assertFalse(summary(rows, 50)['passed'])
