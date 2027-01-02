import unittest
import numpy as np
import rival
from vibeweights import growth12, head12


class RivalTest(unittest.TestCase):
    def test_budget_and_independent_signal(self):
        keys = [format(i, '06b') for i in range(32)]
        teach, extra = keys[:24], keys[24:]
        labels = {x: int(x[2] == '1') for x in keys}
        streams = [[float((2*labels[x]-1) * sign) for x in teach]
                   for sign in (1, -1, 1, -1)]
        asked = []
        def oracle(x):
            self.assertIn(x, keys)
            self.assertNotIn(x, asked)
            asked.append(x)
            return labels[x]
        head = rival.learn(teach, extra, streams, oracle, 8)
        self.assertTrue(head12.valid(head))
        self.assertLessEqual(len(asked), 8)
        self.assertTrue(all(growth12.infer(head, x) == labels[x] for x in keys))
        self.assertTrue(all(growth12.infer(head, format(i, '06b')) == int(format(i, '06b')[2] == '1') for i in range(64)))

    def test_permutation_and_zero_budget(self):
        keys = [format(i, '06b') for i in range(32)]
        streams = [[float((i * (j+1)) % 7 - 3) for i in range(24)] for j in range(4)]
        def forbidden(_):
            self.fail('zero budget')
        a = rival.learn(keys[:24], keys[24:], streams, forbidden, 0)
        b = rival.learn(keys[:24], keys[24:], streams[::-1], forbidden, 0)
        self.assertEqual(a, b)
        self.assertTrue(head12.valid(a))

    def test_invalid_inputs(self):
        keys = [format(i, '06b') for i in range(32)]
        with self.assertRaises(ValueError):
            rival.learn(keys[:24], keys[24:], [[0.]*24]*3, lambda _: 0)
        with self.assertRaises(ValueError):
            rival.learn(keys[:24], keys[24:], [[float('nan')]*24]*4, lambda _: 0)
        with self.assertRaises(ValueError):
            rival.learn(keys[:24], keys[24:], [[0.]*24]*4, lambda _: True)


class TieTest(unittest.TestCase):
    def test_complement_order_stable_across_reductions(self):
        for delta in [-1e-14,0,1e-14]:
            self.assertEqual(rival._pick(np.array([.6,.1+delta,.1-delta])),1)
        self.assertEqual(rival._pick(np.array([.1,.1-1e-8])),1)


if __name__ == '__main__':
    unittest.main()
