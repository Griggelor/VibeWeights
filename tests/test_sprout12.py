"""Synthetic growth controls. No task bank, teacher or examiner."""
from itertools import combinations
import unittest

from vibeweights.paths12 import FEATURES, Paths
from vibeweights.sprout12 import Growth


POINTS = tuple(f'{i * 19 % 64:06b}' for i in range(32))
TEACH, EXTRA = POINTS[:24], POINTS[24:]
SOURCES = tuple(tuple(int(x[i]) for x in TEACH) for i in range(4))
PARAMS = tuple(int(feature == 'pool') for feature in FEATURES)


def target(x):
    # Strict majority over six literals, with the fourth inverted.
    return int(sum(map(int, x)) + 1 - 2 * int(x[3]) >= 4)


def predict(head, x):
    bits = [2 * int(b) - 1 for b in x]
    if head['kind'] == 'hidden':
        bits += [a * b for a, b in combinations(bits, 2)]
    return int(sum(w * v for w, v in zip(head['weights'], bits, strict=True))
               + head['bias'] > 1e-10)


def advance(model, count):
    for _ in range(count):
        ticket, x = model.issue()
        model.reply(ticket, target(x))


class GrowthTest(unittest.TestCase):
    def setUp(self):
        self.model = Growth(TEACH, EXTRA, SOURCES, PARAMS)

    def test_forecast_precedes_update_and_fixed_is_not_served(self):
        model = self.model
        control = Paths(TEACH, EXTRA, SOURCES, PARAMS)
        mistakes = [0] * 4
        served = 0
        # Derive the fixed ranking independently from its immutable inputs.
        scores = [round(sum(column)/len(column), 8) for column in zip(*model._scores)]
        losses = [0] * len(scores)
        for step in range(1, 17):
            before = model.contest()
            ticket, x = model.issue()
            self.assertEqual(before, model.contest())
            y = target(x)
            j = POINTS.index(x)
            if step >= 5:
                fixed = min(range(len(scores)), key=lambda i: (losses[i], -scores[i], i))
                mistakes[0] += int((model._votes[fixed, j] > 0) != y)
                for i, head in enumerate(before.heads[1:], 1):
                    mistakes[i] += predict(head, x) != y
                served += predict(before.head, x) != y
            for i, vote in enumerate(model._votes[:, j]):
                losses[i] += int((vote > 0) != y)
            model.reply(ticket, y)
            after = model.contest()
            self.assertEqual(after.count, step)
            self.assertEqual(after.mistakes, tuple(mistakes))
            for head, errors in zip(after.heads, after.errors, strict=True):
                self.assertEqual(errors, sum(predict(head, key) != bit
                                            for _, key, bit, _ in model.history))
            if step <= 10:
                other, point = control.issue()
                self.assertEqual(point, x)
                control.reply(other, y)
                self.assertEqual(model.decision(), control.decision())
                self.assertEqual(after.head, control.decision().head)
                self.assertEqual(after.winner, 0)
            elif step == 11:
                self.assertIsNotNone(control.decision().head)
                self.assertIsNone(control.issue())
                self.assertEqual((mistakes[0], served), (3, 4))
                self.assertEqual(after.errors, (1, 0, 0, 0))
                self.assertEqual(after.winner, 1)
                self.assertEqual(sum(bool(w) for w in after.head['weights']), 4)
            if step >= 11:
                self.assertIsNone(model.decision().head)
                self.assertIsNotNone(after.head)
                self.assertEqual(after.errors[0], min(losses))
                self.assertEqual(after.winner, min(range(4), key=lambda k:
                                 (3*after.errors[k] + mistakes[k], after.errors[k], k)))
                if step == 15:
                    self.assertEqual(after.winner, 2)

    def test_correction_restores_incumbent_then_replays_growth(self):
        model = self.model
        advance(model, 11)
        original = model.contest()
        self.assertIsNone(model.decision().head)
        ticket, x, y, _ = model.history[-1]
        model.reply(ticket, 1 - y, revision=2)
        self.assertIsNotNone(model.decision().head)
        self.assertEqual(model.contest().head, model.decision().head)
        self.assertNotEqual(model.contest(), original)
        model.reply(ticket, target(x), revision=3)
        self.assertEqual(model.contest(), original)
        clean = Growth(TEACH, EXTRA, SOURCES, PARAMS)
        advance(clean, 11)
        self.assertEqual(clean.contest(), model.contest())
        advance(model, 4)
        advance(clean, 4)
        self.assertEqual(clean.contest(), model.contest())
        self.assertEqual([x for _, x, _, _ in clean.history],
                         [x for _, x, _, _ in model.history])

    def test_missing_replies_restart_and_exhaustion(self):
        model = self.model
        self.assertIsNone(model.contest().head)
        advance(model, 11)
        state = model.contest()
        questions = [model.issue() for _ in range(21)]
        self.assertIsNone(model.issue())
        self.assertEqual({x for _, x, _, _ in model.history}, set(POINTS))
        ordered = Growth.load(model.dump(), TEACH, EXTRA, PARAMS)
        for ticket, x in questions:
            ordered.reply(ticket, target(x))
        for ticket, x in reversed(questions[1:]):
            model.reply(ticket, target(x))
        self.assertEqual(state, model.contest())
        resumed = Growth.load(model.dump(), TEACH, EXTRA, PARAMS)
        self.assertEqual(state, resumed.contest())
        ticket, x = questions[0]
        resumed.reply(ticket, target(x))
        self.assertEqual(resumed.contest(), ordered.contest())
        self.assertEqual(resumed.contest().count, 32)
        self.assertIsNone(resumed.issue())

    def test_consistent_mutant_survives_equal_loss_challengers(self):
        for _ in range(15):
            previous = self.model.contest().heads[1]
            ticket, x = self.model.issue()
            votes = x[:4].count('0') + x[4:].count('1')
            self.model.reply(ticket, int(votes > 3))
        state = self.model.contest()
        self.assertEqual(state.errors[:2], (1, 0))
        self.assertEqual(state.heads[1], previous)

    def test_checkpoints_are_not_interchangeable(self):
        base = Paths(TEACH, EXTRA, SOURCES, PARAMS)
        for cls, model in ((Growth, base), (Paths, self.model)):
            with self.assertRaises(ValueError):
                cls.load(model.dump(), TEACH, EXTRA, PARAMS)

    def test_source_invariance_and_cached_head_isolation(self):
        other = Growth(TEACH, EXTRA, [tuple(5 - 2*y for y in row)
                                      for row in reversed(SOURCES)], PARAMS)
        for _ in range(16):
            advance(self.model, 1)
            advance(other, 1)
            self.assertEqual(self.model.history[-1][1], other.history[-1][1])
            snapshot = self.model.contest()
            for head in snapshot.heads:
                head['weights'].clear()
            self.assertEqual(self.model.contest(), other.contest())


class PortableRegression(unittest.TestCase):
    def test_rounding_at_boundary_and_row_order(self):
        import numpy as np
        from vibeweights import sprout12 as z
        ids = [11,29,38,52,7,1,35,30,25,44,42,14,8,49,62,10,34,9,21,3,12,63,19,51]
        y = np.array(list(map(int,'100000000011000100000011')))
        a = z._features(tuple(format(i,'06b') for i in ids))
        head = z._ridge(a,y,'hidden')
        self.assertEqual(head['weights'][10],-0.135686523254)
        for kind in ('linear','hidden'):
            fit = z._ridge(a,y,kind)
            self.assertEqual(fit,z._ridge(a[::-1],y[::-1],kind))
            # Verify the original optimization problem including a free bias.
            x = a if kind=='hidden' else a[:,[0,1,2,3,4,5,-1]]
            w = np.array(fit['weights']+[fit['bias']])
            gradient = x.T@(x@w-(2*y-1))
            gradient[:-1] += 2*w[:-1]
            self.assertLess(float(np.max(abs(gradient))),2e-10)
            constant = z._ridge(a,np.ones_like(y),kind)
            self.assertEqual(constant['bias'],1.)
            self.assertFalse(any(constant['weights']))
