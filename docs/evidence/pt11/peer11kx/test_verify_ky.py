"""Small independent falsification cases for the KY reconstruction."""
from copy import deepcopy
from pathlib import Path
import runpy
import unittest

import numpy as np


KY = runpy.run_path(str(Path(__file__).with_name('verify_ky.py')))


class Replay(unittest.TestCase):
    def setUp(self):
        shape = (4, 4, 3, 8, 2)
        self.full, self.age = np.zeros(shape), np.zeros(shape)
        self.effects = np.zeros(shape, dtype=np.int64)

    def picks(self):
        return KY['choices'](self.full, self.age, self.effects)

    def test_jv_packet_order_norm_and_revision(self):
        bank = 32768*np.eye(8, 2048, dtype=np.int64)
        # Published JV packet format, eight positive coordinate directions.
        key = 'f7a9fb0ba71b79c6bb159b4540f704b0f2fbc91494eb6f29125f0191c5798922'
        self.assertEqual(KY['identity'](bank[::-1].astype('>i4')), key)
        bank[0] *= -1
        self.assertNotEqual(KY['identity'](bank), key)
        bank[0] = 0
        with self.assertRaises(ValueError):
            KY['identity'](bank)

    def test_no_current_school_and_no_partial_bank_credit(self):
        for i in range(3):
            self.effects[0, 3, i, 1+i] = (3, 1)
        out = self.picks()
        self.assertEqual(out[0, 3, 0].tolist(), ([0]*6 + list(range(8)))*2)
        for i in range(3):
            expected = [i+1, i+1, (i+1)%3+1, i+1, 0, 0]
            self.assertEqual(out[1, 0, i, :6].tolist(), expected)
            self.assertEqual(out[1, 0, i, 14:20].tolist(), [0]*6)
        self.effects[1:, :, :, 6] = (9, 0)
        changed = self.picks()
        self.assertTrue(np.array_equal(out[:2], changed[:2]))
        self.assertEqual(changed[2, 0, 0, 0], 6)

    def test_residual_prior_shrinkage_and_clipped_damage(self):
        self.age[..., 2, :] = (1, 2)
        self.effects[0, :, :, 2] = (3, 0)
        # First residual (+2,-2) is halved. Negative damage must not add reward.
        self.full[..., 3, 0] = 1.1
        self.assertEqual(self.picks()[1, 0, 0, :6].tolist(), [3, 2, 3, 2, 3, 0])
        self.full[..., 3, 0] = .9
        self.assertEqual(self.picks()[1, 0, 0, :6].tolist(), [2, 2, 2, 2, 3, 0])
        # Next residual (-1,0) dilutes the first to (+1/3,-2/3).
        self.effects[1, :, :, 2] = (0, 2)
        self.assertEqual(self.picks()[2, 0, 0, 0], 3)

    def test_cold_pure_age_and_nine_digit_ties(self):
        self.age[..., 5, 0] = 1
        self.full[..., 1, 0] = 4e-10
        self.assertEqual(self.picks()[0, 0, 0, :6].tolist(), [0, 5, 0, 5, 0, 5])
        self.full[..., 1:3, 0] = 6e-10
        self.assertEqual(self.picks()[0, 0, 0, :6].tolist(), [1, 5, 1, 5, 1, 5])

    def test_same_totals_different_questions(self):
        hits = np.zeros((3, 8, 16), dtype=bool)
        hits[..., 8:] = True
        picks = np.array([[0, 1], [0, 2], [0, 3]])
        for i in range(3):
            hits[i, 1+i, :i+1] = True
            hits[i, 1+i, 8+i] = False
        counts = KY['overlap'](hits, picks)
        self.assertEqual(counts, [[0]*6, [1, 1, 1, 3, 0, 0]])
        hits[1, 2, [0, 5]] = [False, True]
        hits[1, 2, [8, 9]] = [False, True]
        self.assertEqual(KY['overlap'](hits, picks)[1], [2, 2, 0, 1, 1, 0])
        hits[2, 0, 0] = True
        with self.assertRaises(ValueError):
            KY['overlap'](hits, picks)

    def test_wire_rejects_mutations_even_if_counts_agree(self):
        expected = dict(published=0, rows=[dict(peers=1, key='a', picks=[1, 0])],
                        overlap=[dict(counts=[[0, 1, 0, 0, 0, 0]])])

        def check(data):
            KY['verify'](KY['wire'](data) + b'\n', expected)

        check(expected)
        for field, replacement in (('peers', True), ('key', 'b'), ('picks', [0, 1])):
            altered = deepcopy(expected)
            altered['rows'][0][field] = replacement
            with self.assertRaises(ValueError):
                check(altered)
        altered = deepcopy(expected)
        altered['overlap'][0]['counts'][0][:2] = [2, 0]
        with self.assertRaises(ValueError):
            check(altered)


if __name__ == '__main__':
    unittest.main()
