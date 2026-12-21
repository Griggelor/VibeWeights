"""Independent, synchronous two-readout simulation using scalar recurrences."""
from copy import deepcopy
from pathlib import Path
import math
import random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
try:
    import exchange11d
finally:
    sys.path.pop(0)


def dot(a, b):
    return math.fsum(x*y for x,y in zip(a, b, strict=True))


def unit(h):
    norm = math.sqrt(dot(h[:4], h[:4]))
    return [w/norm for w in h[:4]]


def infer(core, pair, x):
    head, offset = pair
    shift = dot(x, offset)
    hidden = [math.tanh(dot(row,x) + shift*w) for row,w in zip(core,unit(head),strict=True)]
    return hidden, .5 + .5*math.tanh(dot(head,hidden+[1.])/2)


def learn(core, pair, batch):
    for x, y in batch:
        h,d = pair
        z,p = infer(core, pair, x)
        change = .08*(y-p)
        new = [w + change*v for w,v in zip(h, z+[1.])]
        gradient = [w*change*(1-t)*(1+t) for w,t in zip(h[:4],z)]
        # Project u_old d^T + gradient x^T onto the updated readout direction.
        keep, add = dot(unit(new),unit(h)), dot(unit(new),gradient)
        pair = new, [keep*a + add*b for a,b in zip(d,x)]
    return pair


def combine(mine, peer, sign):
    return tuple([(3*x+sign*y)/4 for x,y in zip(a,b)] for a,b in zip(mine,peer))


def label(owner, world, x):
    a,b,c,_ = x
    if owner == "a":
        return 5*a + 3*c > 7*b
    return 5*a > 7*b + 2*c if world == "near" else 7*b + 3*c > 5*a


def scalar_round(core, heads, groups, mode, world, withdrawn=None):
    """Both proposals depend exclusively on the prior heads."""
    updated, events = {}, {}
    for who, peer in (("b","a"), ("a","b")):  # Reverse the implementation's order.
        own = heads[who]
        pool = groups[who]
        ranking = sorted(range(32), key=lambda i: abs(infer(core, own, pool[i])[1]-.5))
        ids = sorted(ranking[:8])
        labels = [None if (who,i) == withdrawn else int(label(who,world,pool[i])) for i in ids]
        batch = [(pool[i],y) for i,y in zip(ids,labels) if y is not None]
        candidates = {0:own, 1:combine(own,heads[peer],1), -1:combine(own,heads[peer],-1)}
        errors = {k:sum((infer(core,pair,x)[1]>=.5) != y for x,y in batch)
                  for k,pair in candidates.items()}
        selected = 0
        if mode == "blind":
            selected = 1
        elif mode in ("gated", "positive", "to_"+who):
            options = [1] if mode == "positive" else [1,-1]
            best = min(options, key=errors.get)
            if errors[best]+2 <= errors[0]:
                selected = best
        updated[who] = learn(core, candidates[selected], batch)
        events[who] = dict(indices=ids, labels=labels, pick=selected,
                           errors=[errors[k] for k in (0,1,-1)], forwards=56, updates=len(batch))
    return updated, events


def fixture():
    rng = random.Random(93571)

    def vector(n):
        return [rng.uniform(-1,1) for _ in range(n)]

    core = [vector(4) for _ in range(4)]
    base = dict(shared=core, heads=dict(switch=vector(5)))
    heads = {key:(vector(5), vector(4)) for key in ("a","b")}
    menus = [{key:[tuple(vector(3))+(1.,) for _ in range(32)] for key in heads} for _ in range(24)]
    return base, heads, menus


class ExchangeAudit(unittest.TestCase):
    def test_synchronous_trajectories(self):
        base, initial, menus = fixture()
        frozen = deepcopy((base, initial, menus))
        for mode in ("solo", "blind", "gated", "positive", "to_a", "to_b"):
            for world in ("near", "far"):
                with self.subTest(mode=mode, world=world):
                    reference = current = initial
                    for groups in menus:
                        reference, expected = scalar_round(base["shared"], reference, groups, mode, world)
                        current, event = exchange11d.advance(
                            base, current, groups, mode, lambda who,i,x: int(label(who,world,x)))
                        self.assertEqual(event, expected)
                        for who in ("a","b"):
                            for got,want in zip(current[who], reference[who], strict=True):
                                self.assertLess(math.dist(got, want), 1.e-10)
        self.assertEqual((base, initial, menus), frozen)

    def test_withdrawal_changes_tied_offer_only_for_one_owner_in_current_round(self):
        base, initial, menus = fixture()
        common, _ = scalar_round(base["shared"], initial, menus[0], "gated", "near")
        outputs = []
        for withdrawn, errors, pick in ((None, [4,2,2], 1), (("a",16), [3,2,2], 0)):
            def teacher(who, i, x):
                return None if withdrawn == (who,i) else int(label(who, "near", x))

            actual, event = exchange11d.advance(base, common, menus[1], "gated", teacher)
            _, expected = scalar_round(base["shared"], common, menus[1], "gated", "near", withdrawn)
            self.assertEqual(event, expected)
            self.assertEqual(event["a"]["errors"], errors)
            self.assertEqual(event["a"]["pick"], pick)
            outputs.append(actual)
        self.assertEqual(outputs[0]["b"], outputs[1]["b"])
        self.assertNotEqual(outputs[0]["a"], outputs[1]["a"])
