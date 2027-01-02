import json
import unittest
from vibeweights.phrasing12 import fit, rank

A = 'a' * 64
B = 'b' * 64
C = 'c' * 64


class PhrasingTests(unittest.TestCase):
    def test_learned_overlap_and_unseen_variant(self):
        model = fit([('polishing wooden furniture', A),
                     ('polish furniture surface', A),
                     ('repairing bicycle wheels', B),
                     ('bicycle tire repair', B)])
        self.assertEqual(rank(model, 'polished furniture')[0][1], A)
        self.assertEqual(rank(model, 'repair bicycle wheel')[0][1], B)
        self.assertGreater(rank(model, 'polished furniture')[0][0], 0)

    def test_order_and_json_roundtrip(self):
        rows = [('red kettle', A), ('blue forest', B), ('red stove', A)]
        model = fit(rows)
        self.assertEqual(model, fit(reversed(rows)))
        loaded = json.loads(json.dumps(model, allow_nan=False))
        self.assertEqual(rank(model, 'red kettles'), rank(loaded, 'red kettles'))

    def test_empty_unknown_and_conflicts(self):
        self.assertEqual(rank(fit([]), 'anything'), [])
        model = fit([('same', B), ('same', A), ('', C)])
        results = rank(model, 'same')
        self.assertEqual([x[1] for x in results], [A, B, C])
        self.assertEqual(results[0][0], results[1][0])
        self.assertEqual(rank(model, ''), [(0.0, A), (0.0, B), (0.0, C)])
        self.assertEqual(rank(model, 'zzzzzzz'), [(0.0, A), (0.0, B), (0.0, C)])

    def test_bad_inputs(self):
        for ident in ('bad', 'g' * 64, None):
            with self.assertRaises(ValueError):
                fit([('text', ident)])
        with self.assertRaises(ValueError):
            fit([(None, A)])
        with self.assertRaises(ValueError):
            rank(fit([]), None)


if __name__ == '__main__':
    unittest.main()
