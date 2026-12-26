"""Differential checks against BW, plus explicit boundary and path oracles."""
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from vibeweights.expert11bn import Specialist
from vibeweights.population11bn import Population
from vibeweights.routing11bt import Router, TRIANGLE, bind
from vibeweights.sensor11bm import Sensor, assimilate, unpack
from vibeweights.team11bw import Team, encode, solo


def fixture(modes, *, learned=False):
    rng = np.random.default_rng(744)
    def values(shape):
        if learned:
            return rng.normal(size=shape).astype(np.float32) * .1
        return np.zeros(shape, np.float32)

    base = unpack(assimilate(tuple(values(shape) for shape in
                                   ((480, 80), 80, (80, 10), 10))))
    pop = Population(base)
    rules = {}
    for i, (mode, slope, threshold) in enumerate(modes, 1):
        gate = np.zeros(481, np.float32)
        gate[0] = slope
        bias = values(10) if learned else np.eye(10, dtype=np.float32)[i]
        reader = Sensor((*base.weights[:2], values((80, 10)), bias))
        key = pop.add(Specialist(base, reader, gate))
        scale = np.eye(60)[TRIANGLE] if mode == "full" else np.ones(60)
        params = b"" if mode == "bias" else np.r_[np.zeros(60), scale].astype("<f2").tobytes()
        rules[key] = bind(mode, solo(pop, key), params + np.array([threshold], "<f4").tobytes())
    return encode(pop.encode(), rules)


class DispatchTest(TestCase):
    def compare(self, blob, x):
        from vibeweights.dispatch11bx import Dispatch
        reference, fast = Team(blob), Dispatch(blob)
        for fallback in (True, False):
            a, b = reference.predict(x, next_allowed=fallback)
            p, q = fast.predict(x, next_allowed=fallback)
            self.assertEqual((a.dtype, b.dtype), (p.dtype, q.dtype))
            np.testing.assert_array_equal(q, b)
            np.testing.assert_array_equal(p.argmax(axis=1), a.argmax(axis=1))
            np.testing.assert_array_equal(p, a)

    def test_strict_bias_distance_boundary_and_both_fallbacks(self):
        from vibeweights.dispatch11bx import Dispatch
        blob = fixture([("bias", 3, 6), ("full", 2, 1), ("diagonal", 1, 4)])
        x = np.zeros((7, 480))
        x[:, 0] = [-1, 0, 1, 1, 1, 2, np.nextafter(2., 3.)]
        x[:, -1] = [0, 0, 1, np.nextafter(1., 2.), 3, 2, 0]
        fast = Dispatch(blob)
        y, ids = fast.predict(x)
        np.testing.assert_array_equal(y.argmax(1), [0, 0, 2, 3, 0, 3, 1])
        np.testing.assert_array_equal(ids > 0, [0, 0, 1, 1, 0, 1, 1])
        z, _ = fast.predict(x, next_allowed=False)
        np.testing.assert_array_equal(z.argmax(1), [0, 0, 0, 0, 0, 0, 1])
        self.compare(blob, x)

    def test_exact_tie_uses_sorted_key_then_eligible_successor(self):
        from vibeweights.dispatch11bx import Dispatch
        blob = fixture([("bias", 1, 0), ("bias", 1, 0)])
        group = Team(blob).group
        a, b = group.keys
        x = np.ones((3, 480))
        np.testing.assert_array_equal(Dispatch(blob).predict(x)[1], [1]*3)
        rules = {k: bind("bias", solo(group, k), np.array([k == a], "<f4").tobytes())
                 for k in (b, a)}
        vetoed = encode(group.encode(), rules)
        fast = Dispatch(vetoed)
        np.testing.assert_array_equal(fast.predict(x)[1], [2]*3)
        np.testing.assert_array_equal(fast.predict(x, next_allowed=False)[1], [0]*3)
        self.compare(vetoed, x)

    def test_singleton_selected_from_larger_batch(self):
        blob = fixture([("bias", 1, .5)], learned=True)
        x = np.random.default_rng(83).normal(size=(37, 480))
        x[:, 0] = .25
        x[0, 0] = 1
        for batch in (x, x[::-1], -x, x[:1], x[:0], x[:2], np.asfortranarray(x)):
            self.compare(blob, batch)
        x[:, 0] = 1
        x[0, 0] = 0
        self.compare(blob, x)
        x[:, 0] = 0
        x[0, 0] = 1
        self.compare(blob, x)

    def test_no_solo_prediction_or_repeated_hidden_layer(self):
        from vibeweights.dispatch11bx import Dispatch
        blob = fixture([("bias", 1, 0), ("full", 2, 1), ("diagonal", 3, 4)], learned=True)
        x = np.random.default_rng(393).normal(size=(99, 480))
        x[:30, -60:] = 0
        for array in (x, x[::-1], x.astype(np.float32), np.asfortranarray(x)):
            self.compare(blob, array)
        fast = Dispatch(blob)
        with patch.object(Population, "predict", side_effect=AssertionError), \
                patch.object(Router, "predict", side_effect=AssertionError), \
                patch.object(Sensor, "scores", side_effect=AssertionError), \
                patch.object(np, "tanh", wraps=np.tanh) as hidden, \
                patch.object(np, "exp", wraps=np.exp) as outputs:
            for policy in (True, False):
                fast.predict(x, next_allowed=policy)
                self.assertEqual(hidden.call_count, 1)
                self.assertEqual(hidden.call_args.args[0].shape, (99, 80))
                self.assertEqual(sum(len(call.args[0]) for call in outputs.call_args_list), len(x))
                hidden.reset_mock()
                outputs.reset_mock()

    def test_partial_blas_tiles_keep_their_original_positions(self):
        blob = fixture([("bias", 1, .2), ("diagonal", 2, 48)], learned=True)
        rng = np.random.default_rng(1284)
        for n in (5, 11, 12, 13, 23, 24, 25, 99, 127, 131, 301):
            x = rng.normal(size=(n, 480))
            x[::3, -60:] = 0
            self.compare(blob, x)
            self.compare(blob, x[::-1])

    def test_invalid_input_and_policy(self):
        from vibeweights.dispatch11bx import Dispatch
        blob = fixture([("bias", 1, 1)])
        with self.assertRaises(ValueError):
            Dispatch(blob[:-1])
        fast = Dispatch(blob)
        x = np.zeros((1, 480))
        for bad in (x[0], x[:, :-1], x*np.nan, x.astype(bool)):
            with self.assertRaises(ValueError):
                fast.predict(bad)
        with self.assertRaises(ValueError):
            fast.predict(x, next_allowed=1)

    def test_column_major_distance_near_threshold(self):
        # Changing the reduction stride can lose or accumulate the small terms
        # differently. The authority is BW on the same input layout.
        x = np.zeros((17, 480), order="F")
        x[:, 0] = 1
        x[:, -60] = 1
        x[:, -59:] = 2.**-27
        for mode in ("full", "diagonal"):
            blob = fixture([(mode, 1, 1)])
            self.compare(blob, x)
            self.compare(blob, x.copy())
