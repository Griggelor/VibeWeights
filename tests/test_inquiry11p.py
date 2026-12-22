import json
import unittest

from vibeweights.inquiry11p import propose


EXAMPLE = ({'B': 15, 'A': 13, 'C': 18}, [('A', 'B', 13, 1, 2)], 17)


class InquiryTests(unittest.TestCase):
    def test_invent_is_deterministic_legal_and_order_independent(self):
        def left(ep):
            return ep[0][ep[1][0][0]] >= ep[1][0][2], ep[2] >= 16
        def right(ep):
            return ep[0][ep[1][0][0]] > ep[1][0][2], ep[2] > 16
        reordered = (dict(sorted(EXAMPLE[0].items())), EXAMPLE[1], EXAMPLE[2])
        one = propose(37, [EXAMPLE], [left, right], 30)
        two = propose(37, [reordered], [left, right], 30)
        self.assertEqual(one, two)
        state, steps, goal = one[0]
        self.assertEqual(len(state), 3)
        self.assertTrue(all(10 <= x <= 22 for x in state.values()))
        self.assertTrue(1 <= len(steps) <= 6 and 0 <= goal <= 45)
        for a, b, t, sign, size in steps:
            self.assertIn(a, state)
            self.assertIn(b, state)
            self.assertNotEqual(a, b)
            self.assertTrue(0 <= t <= 45 and sign in (-1, 1) and 1 <= size <= 5)
        json.dumps(one[1])
        self.assertEqual(one[1]['generated'], 30)
        self.assertEqual(one[1]['discarded'], 0)

    def test_matched_budgets_and_selection(self):
        offers = [({'A': 10, 'B': 12, 'C': 14}, [('A', 'B', i, 1, 1)], 12)
                  for i in range(10, 14)]
        calls = []
        def voter1(ep):
            calls.append(1)
            return (0, 0)
        def voter2(ep):
            calls.append(2)
            return (ep[1][0][2] == 12, 0)
        for mode in ('invent', 'offered', 'random', 'repeat'):
            calls.clear()
            chosen, stats = propose(5, [EXAMPLE], [voter1, voter2], 4, mode, offers)
            self.assertEqual((stats['inspected'], stats['predictions'], len(calls)), (4, 8, 8))
            self.assertEqual(stats['generated'], 4 if mode == 'invent' else 0)
            if mode == 'offered':
                self.assertEqual(chosen, offers[2])
                self.assertEqual(stats['disagreement'], 2)
            if mode == 'repeat':
                self.assertEqual(chosen[1:], EXAMPLE[1:])

    def test_limits_and_invalid_inputs(self):
        for seed in range(20):
            ep, _ = propose(seed, [], [lambda ep: (0, 0)], 8, min_steps=3, max_steps=3)
            self.assertEqual(len(ep[1]), 3)
        with self.assertRaises(ValueError):
            propose(1, [], [lambda ep: (0, 0)], 2, 'repeat')
        with self.assertRaises(ValueError):
            propose(1, [EXAMPLE], [lambda ep: (0, 0)], 1, 'offered', [EXAMPLE])
        with self.assertRaises(ValueError):
            propose(1, [], [], 1)


if __name__ == '__main__':
    unittest.main()
