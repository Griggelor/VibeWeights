import json
import unittest
import random

from vibeweights.induction11o import Induction
from vibeweights.school10 import encode


def examples(seed, count, unrestricted=False):
    rng = random.Random(seed)
    rows = []
    for i in range(count):
        trigger = i % 2
        outcome = (i // 2) % 2
        threshold = rng.randint(-20, 20)
        source = threshold + (rng.randint(1, 10) if trigger else -rng.randint(1, 10))
        old = rng.randint(-30, 30)
        first = rng.choice([-1, 1]) if not unrestricted else rng.choice([-7, -5, -3, 3, 5, 7])
        second = rng.randint(2, 9)
        updated = old + first * second if trigger else old
        # Place goals on both sides, close enough to expose the update.
        goal = updated + (rng.randint(-2, 0) if outcome else rng.randint(1, 3))
        rows.append(((source, threshold, old, first, second, goal), outcome, trigger))
    return rows


class InductionTests(unittest.TestCase):
    def test_learns_and_ablation_survives_roundtrip(self):
        train, test = examples(4, 64), examples(5, 128)
        model = Induction().fit(train)
        assert all(model.step(x) == (x[2] + (x[3] * x[4] if b else 0), b)
                   for x, _, b in test)
        parents = model.parents()
        assert parents
        assert any(model.step(x, drop=parents[0]) != model.step(x) for x, _, b in test if b)
        restored = Induction.restore(json.loads(encode(model.state())))
        assert restored.details() == model.details()
        assert [restored.step(x, drop=parents[0]) for x, _, _ in test] == [model.step(x, drop=parents[0]) for x, _, _ in test]
        info = model.details()
        assert info['parents'][0]['solo_errors']
        assert info['trials'] > 5
        assert len(encode(model.state())) < 4_000_000


    def test_unrestricted_product_and_flat_control(self):
        train, test = examples(10, 64, True), examples(11, 128, True)
        deep = Induction().fit(train)
        flat = Induction().fit(train, flat=True)
        assert all(deep.step(x) == (x[2] + (x[3] * x[4] if b else 0), b) for x, _, b in test)
        assert flat.details()['generations'] == 1
        assert flat.details()['effect_errors'][1] > 0
        assert flat.state()['trials'] < deep.state()['trials']
