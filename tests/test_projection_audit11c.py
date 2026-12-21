"""Cross-check PT11C5 via a four-coefficient recurrence, without a working matrix."""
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
    from trial_projected11c import fit
finally:
    sys.path.pop(0)


def dot(a, b):
    return math.fsum(x*y for x,y in zip(a, b, strict=True))


def unit(weights):
    norm = math.sqrt(dot(weights, weights))
    return [w/norm for w in weights]


def infer(core, head, offset, x):
    d = dot(offset, x)
    hidden = [math.tanh(dot(row, x) + a*d) for row,a in zip(core, unit(head[:4]))]
    score = dot(head, hidden + [1.])
    return hidden, .5 + .5*math.tanh(score/2)


def scalar_fit(base, seed, mode):
    core, head = base["shared"], base["heads"]["switch"]
    offset = [0.]*4
    events = []
    rng = random.Random(int(sha256(f"pt11c-v1:teach:{seed}".encode()).hexdigest(), 16))
    for _ in range(24):
        pool = [[rng.uniform(-1,1) for _ in range(3)] + [1.] for _ in range(32)]
        rank = list(range(32))
        if mode == "uncertain":
            rank.sort(key=lambda i: abs(infer(core, head, offset, pool[i])[1]-.5))
        events.append(sorted(rank[:8]))
        for i in events[-1]:
            x = pool[i]
            hidden, p = infer(core, head, offset, x)
            delta = .08*((5*x[0] + 3*x[2] > 7*x[1]) - p)
            gradient = [delta*w*(1-h)*(1+h) for w,h in zip(head[:4], hidden)]
            old = unit(head[:4])
            head = [w + delta*h for w,h in zip(head, hidden + [1.])]
            new = unit(head[:4])
            # Project u_old d^T + gradient x^T directly onto u_new.
            keep, add = dot(new, old), dot(new, gradient)
            offset = [keep*d + add*v for d,v in zip(offset, x)]
    receipt = sha256(json.dumps(events, separators=(",", ":")).encode()).hexdigest()
    return head, offset, receipt


class ProjectionAudit(unittest.TestCase):
    def test_projected_updates_match_four_scalar_recurrences(self):
        seed = 19371
        core = [[.2,-.7,.1,.4], [.6,.4,-.3,-.1], [-.3,.5,.1,.7], [.8,-.4,.1,.5]]
        start = dict(shared=core, heads=dict(switch=[.1,.2,-.3,.4,.7]))
        original = deepcopy(start)
        for mode in ("random", "uncertain"):
            with self.subTest(mode=mode):
                head, offset, expected = scalar_fit(original, seed, mode)
                payload, receipt = fit(start, seed, mode)
                saved_head, saved_offset = json.loads(payload)
                self.assertEqual(start, original)
                self.assertEqual(receipt, expected)
                self.assertLess(math.dist(saved_head, head), 1.e-11)
                self.assertLess(math.dist(saved_offset, offset), 1.e-11)
