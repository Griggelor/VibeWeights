import itertools
import unittest

import opponent
from vibeweights import growth12 as g


class OpponentTests(unittest.TestCase):
    def setUp(self):
        self.points = [''.join(p) for p in itertools.product('01', repeat=6)]
        self.teach = self.points[:24]
        self.extra = self.points[24:32]

    def test_selects_correct_source_and_generalizes(self):
        # Four independently defined source functions, with a different target
        # in each run and varied input order. All 32 unused inputs are held out.
        funcs = [lambda x: int(x[0] == '1'), lambda x: int(x[1] == '1'),
                 lambda x: int(x[2] == '1'), lambda x: int(x[3] == '1')]
        # Spread the teaching inputs over the cube so every source varies.
        teach = self.points[::2][:24]
        extra = self.points[1::2][:8]
        streams = [[(2 * f(x) - 1) * (1 + i / 30) for i, x in enumerate(teach)]
                   for f in funcs]
        for target in funcs:
            calls = []
            def oracle(x):
                calls.append(x)
                return target(x)
            head = opponent.learn(teach, extra, streams, oracle)
            self.assertEqual(len(calls), 8)
            self.assertEqual(len(set(calls)), 8)
            self.assertTrue(set(calls) <= set(teach + extra))
            self.assertEqual([g.infer(head, x) for x in self.points],
                             [target(x) for x in self.points])

    def test_unreliable_sources_budget_and_order(self):
        teach = self.points[::2][:24]
        extra = self.points[1::2][:8]
        target = lambda x: int(x[4] == '1')
        streams = [[float(2 * int(x[i] == '1') - 1) for x in teach]
                   for i in range(4)]
        def run(rows):
            calls = []
            head = opponent.learn(teach, extra, rows,
                                  lambda x: calls.append(x) or target(x), budget=8)
            return head, calls
        head, calls = run(streams)
        other, reordered = run(list(reversed(streams)))
        self.assertEqual((head, calls), (other, reordered))
        self.assertEqual([g.infer(head, x) for x in self.points],
                         [target(x) for x in self.points])
        calls = []
        opponent.learn(teach, extra, streams, lambda x: calls.append(x), budget=0)
        self.assertEqual(calls, [])

    def test_invalid_inputs_and_bad_oracle(self):
        streams = [[1.] * 24 for _ in range(4)]
        with self.assertRaises(ValueError):
            opponent.learn(self.teach, self.extra, streams[:3], lambda x: 0)
        with self.assertRaises(ValueError):
            opponent.learn(self.teach, self.extra, streams, lambda x: True)
        with self.assertRaises(ValueError):
            opponent.learn(self.teach, self.extra, streams, lambda x: 0, budget=9)
        with self.assertRaises(ValueError):
            opponent.learn(self.teach, self.teach[:1], streams, lambda x: 0)


if __name__ == '__main__':
    unittest.main()
