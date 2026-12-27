"""Independent world enumeration, selection isolation, and simulated feedback controls."""
from itertools import combinations, product
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import trial11da as lab
from vibeweights.risk11da import _cost, _events, select


def _scores():
    return {(topic, word): value for topic in 'abcd'
            for word, value in zip('abcdefgh', (1., -2., 0., 1., 1., 1., 1., 1.))}


def _worlds(a, b, sign, check_a, check_b):
    # All topic medians are 1. Enumerate true polarities directly.
    loss = 0.
    for x, y in product((-1, 1), repeat=2):
        prob = 1.
        for value, label in ((a, x), (b, y)):
            error = .5/(1 + abs(value))
            prob *= 1-error if value*label > 0 else error
        pred = (x if check_a else a)*sign < 0 and (y if check_b else b) > 0
        actual = x*sign < 0 and y > 0
        if actual != pred:
            loss += prob * (4 if pred else 1)
    return loss


class Risk(unittest.TestCase):
    def test_all_four_review_combinations(self):
        for a, b, sign in product((-2., 0., 1.), (-2., 0., 1.), (-1, 1)):
            cost = _cost(_events(a, 1., -sign), _events(b, 1., 1))
            for i, j in product((0, 1), repeat=2):
                self.assertAlmostEqual(cost[i, j]/1e12, _worlds(a, b, sign, i, j), places=11)

    def test_global_minimum_and_request_dependence(self):
        scores = _scores()
        # Two interacting topics with three live words each, including abstentions.
        left, right = [[(topic, w) for w in 'abc'] for topic in 'ab']
        orders = list(product(left, right, (1, -1))) + list(product(right, left, (1,)))
        orders += [(left[2], right[1], 1)]*9
        choice = select(scores, orders)

        def risk(plan):
            return sum(_worlds(scores[x], scores[y], sign, x in plan, y in plan)
                       for x, y, sign in orders)

        plans = [a + b for a, b in product(combinations(left, 2), combinations(right, 2))]
        self.assertAlmostEqual(risk(choice), min(map(risk, plans)))
        self.assertEqual(choice, select(dict(reversed(scores.items())), reversed(orders)))
        single = select(scores, [(('a', 'h'), ('b', 'h'), -1)])
        self.assertTrue({('a', 'h'), ('b', 'h')} <= set(single))
        self.assertNotEqual(choice, single)
        self.assertEqual(single[4:], (('c', 'a'), ('c', 'b'), ('d', 'a'), ('d', 'b')))

    def test_bad_requests_and_untrusted_feedback(self):
        scores = _scores()
        order = (('a', 'a'), ('b', 'a'), -1)
        for bad in ([], [order]*3073, [(order[0], order[0], 1)], [(*order[:2], True)]):
            with self.assertRaises(ValueError):
                select(scores, bad)
        with self.assertRaises(ValueError):
            select(scores | {order[0]: float('nan')}, [order])
        question = (order[0],)
        good = ('simulated-inventory', order[0], 1)
        for records in ([], [good, good], [good, (*good[:2], -1)], [('other', order[0], 1)],
                        [(good[0], order[1], 1)], [(*good[:2], True)]):
            with self.assertRaises(ValueError):
                lab._feedback(question, records)

    def test_no_poles_or_order_in_selection_and_known_losses(self):
        # A synthetic head with one wrong low-margin vote. No CT model is read.
        inv = lab.cw.cv.FRESH
        votes = lab.cw.labels(inv)

        class Fake:
            names = tuple(inv)

            def scores(self, word):
                return [(-.1 if word == 'frosty' else 1.) * votes.get((t, word), 0)
                        for t in self.names]

            def predict(self, t, word):
                return 1 if self.scores(word)[self.names.index(t)] > 0 else -1

            def pack(self):
                return b'toy'

        with patch.object(lab.cw, 'revise', side_effect=ValueError('forced rejection')):
            row = lab.run(Fake(), inv)
            reversed_labels = {t: [list(reversed(g)) for g in pair[::-1]]
                               for t, pair in reversed(inv.items())}
            other = lab.run(Fake(), reversed_labels)
        self.assertEqual(row['asked'], other['asked'])
        self.assertEqual(row['cw_asked'], other['cw_asked'])
        self.assertNotEqual(row['original'], other['original'])
        self.assertEqual(row['original']['loss'], 312)
        self.assertEqual(row['random']['loss'], 234)
        self.assertEqual(row['risk']['loss'], 0)
        self.assertEqual(row['cw']['loss'], 0)
        self.assertFalse(row['win'])
        self.assertFalse(row['revision']['accepted'])
        self.assertGreater(row['first_flipped']['loss'], 0)
        self.assertLess(len(json.dumps(row)), 3000)

    def test_criterion_is_strict_and_blocks_more_unsupported_claims(self):
        a = dict(loss=20, unsupported=3)
        self.assertTrue(lab._win(dict(loss=19, unsupported=3), a, a, a, a))
        self.assertFalse(lab._win(dict(loss=19, unsupported=4), a, a, a, a))
        self.assertFalse(lab._win(a, a, a, a, a))
