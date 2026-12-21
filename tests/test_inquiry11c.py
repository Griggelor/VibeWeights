"""PT11C choice rules, tested without a teacher or an exam."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import call, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
try:
    import inquiry11c as policy
    import trial_rates07 as net
finally:
    sys.path.pop(0)


class InquiryTests(unittest.TestCase):
    def setUp(self):
        self.model = net.initial(1411)
        self.model["heads"]["switch"] = [1., -2., 3., -4., 0.]
        stream = net.rng("inquiry11c-unit")
        self.pool = [tuple(stream.uniform(-1, 1) for _ in range(3))+(1.,)
                     for _ in range(32)]

    def test_equal_forwards_and_no_writes(self):
        prior = deepcopy((self.model, self.pool))
        for mode in policy.MODES:
            with patch.object(net, "forward", wraps=net.forward) as forward, \
                    patch.object(policy, "_distance", wraps=policy._distance) as distance:
                indices = policy.choose(self.model, self.pool, mode)
            self.assertEqual(forward.call_args_list, [call(self.model, "switch", x)
                                                      for x in self.pool])
            self.assertEqual(distance.call_count, 84 if mode == "diverse" else 0)
            self.assertEqual((self.model, self.pool), prior)
            self.assertEqual(indices, sorted(set(indices)))
            self.assertEqual(len(indices), 8)
            self.assertTrue(all(type(i) is int and 0 <= i < 32 for i in indices))
            self.assertEqual(indices, policy.choose(self.model, self.pool, mode))

    def test_uses_scores_and_preserves_input_order(self):
        # The nearest scores alternate above and below .5, at the end of the pool.
        values = [.5 + (-1)**i * (31-i)/64 for i in range(32)]
        for mode in policy.MODES:
            with patch.object(net, "forward", side_effect=[([], p) for p in values]):
                indices = policy.choose(self.model, self.pool, mode)
            if mode == "random":
                self.assertEqual(indices, list(range(8)))
            elif mode == "uncertain":
                self.assertEqual(indices, list(range(24, 32)))
            else:
                self.assertIn(31, indices)
                self.assertTrue(set(indices) <= set(range(16, 32)))

    def test_antipodes_and_repeated_directions_do_not_dominate(self):
        # With a neutral head the top 16 are tied. The first eight point along
        # one axis. A more varied sample includes the other two axes.
        self.model["heads"]["switch"] = [0.]*5
        axes = [(i/8, 0., 0., 1.) for i in (-8, 8, 7, 6, 5, 4, 3, 2)]
        axes += [(0., i/4, 0., 1.) for i in range(1, 5)]
        axes += [(0., 0., i/4, 1.) for i in range(1, 5)]
        pool = axes + self.pool[16:]
        self.assertEqual(policy.choose(self.model, pool, "uncertain"), list(range(8)))
        self.assertEqual(policy.choose(self.model, pool, "diverse"), [0,1,2,3,4,5,8,12])
        # Break two direction ties using the margin, then the original index.
        scores = [.5]*32
        scores[8], scores[12] = .625, .75
        scores[16:] = [1.]*16
        with patch.object(net, "forward", side_effect=[([], p) for p in scores]):
            self.assertEqual(policy.choose(self.model, pool, "diverse"), [0,1,2,3,4,5,9,13])

    def test_distance_is_to_entire_selected_set(self):
        # Eight antipodal pairs. Each step must add a different line even
        # when an antipode is far away from the single most recent pick.
        self.model["heads"]["switch"] = [0.]*5
        pool = [(s, s*i/8, 0., 1.) for i in range(8) for s in (-1., 1.)] + self.pool[16:]
        self.assertEqual(policy.choose(self.model, pool, "diverse"), list(range(0,16,2)))

    def test_bad_pool_and_mode_fail_before_inference(self):
        invalid = [self.pool[:31], self.pool+[self.pool[0]], self.pool[:31]+self.pool[:1]]
        for row in ((0.,0.,0.,1.), (.2,.3,.4,0.), (.2,.3,.4,1.,1),
                    (.2,.3,.4,True), (.2,.3,float("nan"),1.), (1.01,0.,0.,1.),
                    (.2,.3,.4), (self.pool[0], 1), [1.,0.,0.,1.]):
            invalid.append([row]+self.pool[1:])
        with patch.object(net, "forward") as forward:
            for pool in invalid:
                with self.assertRaises(ValueError):
                    policy.choose(self.model, pool, "diverse")
            with self.assertRaises(ValueError):
                policy.choose(self.model, self.pool, "exam")
            forward.assert_not_called()

    def test_broken_model_and_invalid_probabilities(self):
        for bad in (None, {}, {"shared":[], "heads":{}}, net.initial(1411)):
            with self.assertRaises(ValueError):
                policy.choose(bad, self.pool, "uncertain")
        for invalid in (float("nan"), float("inf"), -.1, 1.1, True):
            with patch.object(net, "forward", return_value=([], invalid)), \
                    self.assertRaises(ValueError):
                policy.choose(self.model, self.pool, "random")
        self.model["shared"][1][1] = float("nan")
        with self.assertRaises(ValueError):
            policy.choose(self.model, self.pool, "uncertain")
