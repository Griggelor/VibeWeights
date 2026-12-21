"""PT11L. Signed retrospective errors, withdrawals and unlabeled query ranking."""
from copy import deepcopy
from unittest import TestCase

from vibeweights.trust11l import estimate, query


class TrustTests(TestCase):
    def test_sparse_evidence_and_unseen_advisers(self):
        x = (1, .2, 0)
        self.assertEqual(estimate(x, []), {})
        self.assertEqual(estimate(x, [(x, {})]), {})
        history = [(x, {"memory": -1}), (x, {"judge": 1, "new": 0})]
        saved = deepcopy(history)
        self.assertEqual(estimate(x, history), {"memory": -.95/2.95, "judge": 1/3, "new": 0.})
        self.assertEqual(history, saved)

    def test_context_can_reverse_an_estimate(self):
        x, y = (0, .5), (.25, .75)
        history = [(x, {"a": 1}), (y, {"a": -1})]
        # Squared distance 1/8 gives weight 1/3 before aging.
        self.assertAlmostEqual(estimate(x, history)["a"], (.95-1/3)/(2+.95+1/3))
        self.assertAlmostEqual(estimate(y, history)["a"], (.95/3-1)/(3+.95/3))
        self.assertAlmostEqual(estimate(x, history, local=False)["a"], (.95-1)/3.95)
        self.assertEqual(estimate(x, history, local=False), estimate(y, history, local=False))

    def test_withdrawal_preserves_age_and_names_can_return(self):
        x = (.2,)
        history = [(x, {"a": 1}), (x, {"a": -1, "b": .7}), (x, {"a": 0})]
        self.assertLess(estimate(x, history)["a"], 0)
        history[1][1].clear()
        self.assertEqual(estimate(x, history), {"a": .95**2/(3+.95**2)})
        self.assertLess(estimate(x, history)["a"], estimate(x, history[::2])["a"])

    def test_population_variance_and_rounded_ties(self):
        pool = {"a": [.5, .5-6e-7, .5-8e-7, 0, 1], "b": [.5, .5+6e-7, .5+8e-7, 1, 0]}
        saved = deepcopy(pool)
        # Population variance at index 1 rounds to zero. Sample variance would not.
        self.assertEqual(query(pool, 5), [3, 4, 2, 0, 1])
        self.assertEqual(query(dict(reversed(pool.items())), 3), [3, 4, 2])
        self.assertEqual(query({"a": pool["a"]}, 2), [0, 1])
        self.assertEqual(query({"a": []}, 0), [])
        self.assertEqual(pool, saved)

    def test_history_pool_and_context_can_grow(self):
        x = (.125,)*128
        errors = {str(i): .75 for i in range(1025)}
        history = [(x, {})]*1500+[(x, errors)]
        self.assertEqual(estimate(x, history), dict.fromkeys(errors, .25))
        self.assertEqual(query({k: [0., int(k)%2] for k in errors}, 2), [1, 0])
        self.assertEqual(query({"x": [0]*4097, "y": [0]*4096+[1]}, 1), [4096])

    def test_invalid_context_history_and_mode(self):
        for x in (None, (), [], [.1], ("0",), (True,), (-.1,), (1.1,), (float("nan"),)):
            with self.assertRaises(ValueError):
                estimate(x, [])
            with self.assertRaises(ValueError):
                estimate((1,), [(x, {})], local=False)
        for history in (None, (), [1], [()], [[(0,)]], [[(0,), []]], [((0, 1), {})]):
            with self.assertRaises(ValueError):
                estimate((0,), history)
        with self.assertRaises(ValueError):
            estimate((0,), [], local=1)

    def test_invalid_names_and_numbers_even_in_unused_rows(self):
        for name in (None, 42, "", " ", "\ud800"):
            with self.assertRaises(ValueError):
                estimate((0,), [((0,), {name: 0})])
            with self.assertRaises(ValueError):
                query({name: [1]}, 0)
        for v in (None, [], False, float("inf"), float("nan"), 10**400, -1.01, 1.01):
            with self.assertRaises(ValueError):
                estimate((0,), [((0,), {"a": v})]+[((0,), {})]*20000)
            with self.assertRaises(ValueError):
                query({"a": [0, v]}, 0)

    def test_invalid_pool_or_budget(self):
        for pool in (None, {}, [], {"a": (1,)}, {"a": [0], "b": []}, {"a": [-.01]}):
            with self.assertRaises(ValueError):
                query(pool, 0)
        for count in (True, 1., "1", -1, 2):
            with self.assertRaises(ValueError):
                query({"a": [.5]}, count)

    def test_signed_influence_and_empty_time_slots(self):
        from vibeweights.trust11l import influence
        x = (.2,)
        self.assertEqual(influence(x, []), 0.)
        rows = [(x, [(.1, -.4)])]
        self.assertAlmostEqual(influence(x, rows), -2.)
        self.assertAlmostEqual(influence(x, [(x, [(-.1, -.4)])]), 2.)
        self.assertAlmostEqual(influence(x, rows+[(x, [])]), -.038/.0195)
        self.assertAlmostEqual(influence((.45,), rows), -.02/.015)
        self.assertAlmostEqual(influence(x, rows+[(x, [(.1, .4)])]), .002/.0295)

    def test_influence_rejects_bad_contrasts(self):
        from vibeweights.trust11l import influence
        for history in ([None], [[(.2,), [None]]], [((.2,), [(0, 3)])], [((.2, .5), [])],
                        [((.2,), [(float("nan"), 1)])], [((.2,), [(True, .1)])]):
            with self.assertRaises(ValueError):
                influence((.2,), history)
        for penalty in (True, 0, float("inf"), 10**400):
            with self.assertRaises(ValueError):
                influence((.2,), [], penalty=penalty)
