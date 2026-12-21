"""PT11D synchronous exchange, receiver-local labels and fixed-cost proposals."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from vibeweights.local11c import local, project

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
try:
    import exchange11d as exchange
    import trial_rates07 as net
finally:
    sys.path.pop(0)


def teach(owner, i, x):
    return int(x[0] + x[1] > x[2]) ^ int(owner == "b")


class ExchangeTests(unittest.TestCase):
    def setUp(self):
        self.base = net.initial(1319)
        self.base["heads"]["switch"] = [1., 0., 0., 0., .1]
        self.heads = {"a": ([1., 0., .2, .5, -.8], [.1, -.4, .5, .2]),
                      "b": ([0., .9, .8, -.2, .6], [.3, .7, .2, -.3])}
        stream = net.rng("exchange11d-unit", 1319)
        self.pools = {who: [tuple(stream.uniform(-1, 1) for _ in range(3))+(1.,)
                             for _ in range(32)] for who in ("a", "b")}

    def test_equal_budgets_even_with_retraction(self):
        for mode in exchange.MODES:
            requests = {"a": [], "b": []}
            with patch.object(net, "forward", wraps=net.forward) as forward, \
                    patch.object(net, "step", wraps=net.step) as step:
                def withdraw(who, i, x):
                    self.assertEqual(step.call_count, 0)
                    self.assertEqual(forward.call_count, 112)
                    self.assertEqual(self.pools[who][i], x)
                    requests[who].append(i)
                    return None if len(requests[who]) == 1 else teach(who, i, x)
                _, events = exchange.advance(self.base, self.heads, self.pools, mode, withdraw)
            self.assertEqual(step.call_count, 14)
            self.assertEqual(forward.call_count, 112 + 14)
            for who, row in events.items():
                self.assertEqual((row["forwards"], row["updates"]), (56, 7))
                self.assertEqual(row["indices"], sorted(set(requests[who])))
                self.assertEqual(len(row["indices"]), 8)
                self.assertIsNone(row["labels"][0])

    def test_blind_mix_both_directions_uses_pre_round_values(self):
        original = deepcopy((self.base, self.heads, self.pools))
        got, events = exchange.advance(self.base, self.heads, self.pools, "blind", lambda *_: None)
        for who, peer in (("a", "b"), ("b", "a")):
            expected = tuple([.75*a + .25*b for a, b in zip(left, right, strict=True)]
                             for left, right in zip(self.heads[who], self.heads[peer], strict=True))
            self.assertEqual(got[who], expected)
            self.assertEqual(events[who]["pick"], 1)
            self.assertEqual(events[who]["updates"], 0)
            self.assertEqual(events[who]["errors"], [0, 0, 0])
            got[who][0][0] += 1
        self.assertEqual((self.base, self.heads, self.pools), original)

    def test_threshold_uses_only_available_labels(self):
        # All first-layer activations are zero. The sender's bias alone changes
        # the receiving prediction, and all eight selected indices tie.
        self.base["shared"] = [[0.]*4 for _ in range(4)]
        for sign in (-1, 1):
            heads = {"a": ([1.,0.,0.,0.,-1.], [0.]*4),
                     "b": ([0.,1.,0.,0.,4.*sign], [0.]*4)}
            for n in (0, 1, 2):
                _, events = exchange.advance(self.base, heads, self.pools, "gated",
                                             lambda who, i, x: 1 if i < n else None)
                self.assertEqual(events["a"]["errors"], [n,0,n] if sign == 1 else [n,n,0])
                self.assertEqual(events["a"]["pick"], sign if n == 2 else 0)
                self.assertEqual(events["a"]["updates"], n)

    def test_policy_ties_and_one_way_controls(self):
        self.assertEqual(exchange.pick("gated", "a", [6,4,4]), 1)
        self.assertEqual(exchange.pick("gated", "a", [6,4,3]), -1)
        self.assertEqual(exchange.pick("positive", "b", [6,4,3]), 1)
        self.assertEqual(exchange.pick("positive", "b", [6,5,3]), 0)
        for who in ("a", "b"):
            for mode in ("to_a", "to_b"):
                self.assertEqual(exchange.pick(mode, who, [4,5,0]), -1 if mode == "to_"+who else 0)

    def test_solo_matches_projected_steps_and_round_trip(self):
        original = deepcopy((self.base, self.heads, self.pools))
        got, events = exchange.advance(self.base, self.heads, self.pools, "solo", teach)
        for who, row in events.items():
            model = local(self.base, *self.heads[who])
            pool = self.pools[who]
            ranked = sorted(range(32), key=lambda i: abs(net.forward(model, "switch", pool[i])[1]-.5))
            self.assertEqual(row["indices"], sorted(ranked[:8]))
            for i in row["indices"]:
                net.step(model, "switch", (pool[i], teach(who, i, pool[i])), 1., 1.)
                expected = (model["heads"]["switch"], project(self.base, model))
                model = local(self.base, *expected)
            self.assertEqual(got[who], expected)
        self.assertEqual((self.base, self.heads, self.pools), original)
        restored = json.loads(json.dumps(dict(reversed(self.heads.items()))))
        reverse = dict(reversed(self.pools.items()))
        for mode in exchange.MODES:
            self.assertEqual(exchange.advance(self.base, restored, reverse, mode, teach),
                             exchange.advance(self.base, self.heads, self.pools, mode, teach))

    def test_peer_labels_cannot_change_same_round(self):
        for mode in exchange.MODES:
            outputs = [exchange.advance(self.base, self.heads, self.pools, mode,
                                        lambda who, i, x: y if who == "a" else teach(who, i, x))
                       for y in (0, 1, None)]
            for heads, events in outputs[1:]:
                self.assertEqual(heads["b"], outputs[0][0]["b"])
                self.assertEqual(events["b"], outputs[0][1]["b"])
            self.assertNotEqual(outputs[0][0]["a"], outputs[1][0]["a"])

    def test_invalid_inputs_fail_closed(self):
        def invalid(heads=self.heads, pools=self.pools, mode="solo", teacher=teach):
            with self.assertRaises(ValueError):
                exchange.advance(self.base, heads, pools, mode, teacher)
        invalid(mode="other")
        invalid(heads={"a": self.heads["a"]})
        invalid(pools={"a": self.pools["a"], "b": self.pools["a"]})
        for label in (True, 1., -1, 2, "0"):
            invalid(teacher=lambda *_: label)
        for bad in ([0.,0.,0.,0.,1.], [1.,2.,3.,4.], [1.,2.,3.,4.,True],
                    [float("nan"),1.,0.,0.,0.]):
            invalid(heads=dict(self.heads, a=(bad, [0.]*4)))
        invalid(heads=dict(self.heads, a=(self.heads["a"][0], [float("inf")]*4)))
        # Both inputs have directions, but the negative offer cancels to zero.
        invalid(heads={"a": ([1.,0.,0.,0.,0.], [0.]*4),
                       "b": ([3.,0.,0.,0.,0.], [0.]*4)})
