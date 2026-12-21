"""Independent scalar replay of PT11C on a development-only model."""
from copy import deepcopy
from hashlib import sha256
import json
import math
from pathlib import Path
import random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
try:
    import core11c
    import inquiry11c
    from trial_rates07 import initial
finally:
    sys.path.pop(0)


SEED = 81739


def development_model():
    model = initial(SEED)
    model["heads"]["switch"] = [0.] * 5
    return model


def checksum(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def readout(core, head, x):
    hidden = [math.tanh(math.fsum(w*v for w,v in zip(row, x))) for row in core]
    inputs = hidden + [1.]
    score = math.fsum(w*v for w,v in zip(head, inputs))
    # Bound on this small fixture is well within the production clamp.
    return inputs, .5 + .5*math.tanh(score/2)


def select(core, head, pool, mode):
    if mode == "random":
        return list(range(8))
    ranked = sorted(range(32), key=lambda i: abs(readout(core, head, pool[i])[1] - .5))
    if mode == "uncertain":
        return sorted(ranked[:8])

    # Nearest projective direction = largest absolute cosine. Minimize
    # this redundancy by exhaustive rescan, with stable uncertainty ties.
    def redundancy(i):
        x = pool[i][:3]
        return max(abs(math.fsum(a*b for a,b in zip(x,y)))/(math.hypot(*x)*math.hypot(*y))
                   for y in (pool[j][:3] for j in selected))

    selected = ranked[:1]
    while len(selected) < 8:
        selected.append(min((i for i in ranked[:16] if i not in selected), key=redundancy))
    return sorted(selected)


def replay(start, pools, rate, mode):
    core, head = start["shared"], start["heads"]["switch"]
    states, choices = {}, []
    for n, pool in enumerate(pools, 1):
        chosen = select(core, head, pool, mode)
        choices.append(chosen)
        for i in chosen:
            x = pool[i]
            hidden, probability = readout(core, head, x)
            label = 5*x[0] + 3*x[2] > 7*x[1]
            change = .08*(label-probability)
            # Build both weight arrays from the pre-update parameters.
            adjustments = [rate*change*w*(1-h)*(1+h) for w,h in zip(head[:4], hidden)]
            core = [[w + d*v for w,v in zip(row, x)] for row,d in zip(core, adjustments)]
            head = [w + change*h for w,h in zip(head, hidden)]
        if n in (8, 24):
            states[n] = core, head
    return states, checksum(choices)


def flatten(rows):
    return [v for row in rows for v in row]


class IndependentAudit(unittest.TestCase):
    def test_pools_and_all_twelve_trajectories(self):
        pools = list(core11c.pools(SEED))
        raw = sha256(f"pt11c-v1:teach:{SEED}".encode()).hexdigest()
        r = random.Random(int(raw, 16))
        self.assertEqual(pools, [[tuple(r.uniform(-1, 1) for _ in range(3))+(1.,)
                                  for _ in range(32)] for _ in range(24)])
        self.assertEqual(len({x for pool in pools for x in pool}), 768)
        start = development_model()
        for mode in ("random", "uncertain", "diverse"):
            for rate in (1., .1, .01, 0.):
                with self.subTest(mode=mode, rate=rate):
                    target, choices = replay(start, pools, rate, mode)
                    actual, log = core11c.train(start, SEED, rate, mode, set())
                    self.assertEqual(start, development_model())
                    self.assertEqual(log["selections"], choices)
                    self.assertEqual(log["cost"], {"forwards":768, "updates":192})
                    self.assertEqual(set(actual), {8, 24})
                    for n, model in actual.items():
                        core, head = target[n]
                        weights = flatten(model["shared"])
                        self.assertLess(math.dist(weights, flatten(core)), 1.e-11)
                        self.assertLess(math.dist(model["heads"]["switch"], head), 1.e-11)
                        for name in start["heads"].keys() - {"switch"}:
                            self.assertEqual(model["heads"][name], start["heads"][name])
                        drift = log["drift"][str(n)]
                        self.assertAlmostEqual(drift["shared"],
                                               math.dist(weights, flatten(start["shared"])), places=12)
                        self.assertAlmostEqual(drift["switch"], math.hypot(*head), places=11)
                        self.assertEqual(start["shared"] == model["shared"], rate == 0.)

    def test_holdout_overlap_even_in_last_unused_position(self):
        start = development_model()
        held = {list(core11c.pools(SEED))[-1][-1]}
        with self.assertRaises(ValueError):
            core11c.train(start, SEED, .1, "random", held)
        self.assertEqual(start, development_model())

    def test_irrelevant_head_and_disjoint_holdout_cannot_steer_selection(self):
        start = development_model()
        altered = deepcopy(start)
        altered["heads"]["omitted"] = [1., -1., 1., -1., .5]
        held = {(0., 1., 0., 1.)}
        a, left = core11c.train(start, SEED, .01, "diverse", set())
        b, right = core11c.train(altered, SEED, .01, "diverse", held)
        self.assertEqual(held, {(0., 1., 0., 1.)})
        self.assertEqual(left["selections"], right["selections"])
        for n in (8, 24):
            self.assertEqual(a[n]["shared"], b[n]["shared"])
            self.assertEqual(a[n]["heads"]["switch"], b[n]["heads"]["switch"])

    def test_direction_ties_and_reversed_vectors(self):
        # All probabilities equal .5. The second direction is opposite to
        # the first, so the two orthogonal directions must win before it.
        pool = [(i/32., 0., 0., 1.) for i in range(1,33)]
        pool[1] = (-1., 0., 0., 1.)
        pool[8:10] = [(0., 1., 0., 1.), (0., 0., 1., 1.)]
        pool[16] = (1., 1., 1., 1.)  # outside the uncertainty shortlist
        model = development_model()
        self.assertEqual(inquiry11c.choose(model, pool, "uncertain"), list(range(8)))
        self.assertEqual(inquiry11c.choose(model, pool, "diverse"), [0,1,2,3,4,5,8,9])
