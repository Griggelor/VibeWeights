"""Small independent checks on the LJ evidence reconstruction."""
from copy import deepcopy
from pathlib import Path
import runpy
import unittest

import numpy as np


LJ = runpy.run_path(str(Path(__file__).with_name('check_lj.py')))


class Transfer(unittest.TestCase):
    def test_fourth_scan_counts_unused_slots_and_old_sources(self):
        registry = LJ['KS']['Registry'](['previously seen'])
        registry.authors.add('used')
        registry.threads.add('blocked')
        examples = [(1, 'used', 'blocked', 'unused quota'), (0, 'used', 'a', 'test'),
                    (0, 'new', 'blocked', 'test'), (0, 'new', 'a', 'previously seen'),
                    (0, 'first', 'b', 'alpha'), (2, 'second', 'c', 'beta')]
        meta, own, other = LJ['panel'](registry, examples, (0,), (2,), 1, 1, 1)
        self.assertEqual(meta['excluded'], dict(full=1, source=2, exact=1))
        self.assertEqual((meta['authors'], meta['threads']), (3, 3))
        self.assertEqual(own.shape, (1, 1, 1, 2048))
        self.assertFalse(np.array_equal(own, other))
        with self.assertRaises(ValueError):
            LJ['panel'](registry, examples, (0,), (2,), 1, 1, 1)

    def test_mutual_ties_and_negative_maximum(self):
        local = np.eye(3, dtype='i8')
        bank = np.array([[-1, -3, -3], [-2, 1, 1], [-3, 1, 1]])
        self.assertEqual(LJ['mutual'](local, bank), [0, -1, -1])
        self.assertEqual(LJ['mutual'](local, bank[::-1]), [2, -1, -1])

    def test_fixed_impulse_outside_local_span(self):
        x = np.zeros((3, 26, 12), dtype='i8')
        for k in range(3):
            x[k, :, k] = 1024
        w, p, _ = LJ['solve'](x[:, :6])
        bank = 32768*np.eye(3, 12, k=6, dtype='i8')
        b = LJ['impulse'](w, p, bank, [0, -1, 2])
        self.assertAlmostEqual(b[6, 0], 3*1024/7)
        self.assertEqual(np.count_nonzero(b), 2)
        for n in (6, 26):
            hard, prior = LJ['solve'](x[:, :n], [b])[2]
            expected = 32768*(3/7)/np.hypot(n/(n+1), 3/7)
            self.assertEqual(prior[0, 6], round(expected))
            self.assertEqual(prior[2, 8], round(expected))
            np.testing.assert_array_equal(prior[1], hard[1])
            self.assertEqual(hard[0, 6], 0)

    def test_single_intervention_acceptance_and_rotation(self):
        x = np.zeros((3, 6, 12), dtype='i8')
        bank = 32768*np.eye(3, 12, dtype='i8')
        for k in range(3):
            x[k, :2, k] = 1024
            x[k, 2:, 6+k] = 1024
            bank[k, k] = 20000
            bank[k, 6+k] = 25954
        latest = LJ['solve'](x)[2][0]
        paths = LJ['mappings'](x, latest, bank)
        self.assertEqual(paths['early'], [0, 1, 2])
        self.assertEqual(paths['selected'], [-1, 1, 2])
        self.assertEqual(paths['shifted'], [2, -1, 1])

    def test_equal_hit_totals_can_hide_a_repair_and_harm(self):
        rows = np.array([[1, 0], [1, 0]])
        native = np.eye(2, dtype='i8')
        data = rows.reshape(2, 1, 2)
        score = LJ['metric'](native[::-1], native, data, None)
        self.assertEqual(score['fixed'], [1, 1, 1])
        self.assertIsNone(score['later'])

    def test_canonical_record_rejects_replaced_controls(self):
        item = dict(f=0, t=10, ids=[1, 0], mode='half')
        for arm in ('own', 'live', *LJ['PRIORS']):
            item[arm] = dict(head=arm, fixed=[4, 1, 1], later=None)
        result = dict(rows=[item], published=0)

        def verify(record):
            LJ['verify'](LJ['wire'](record)+b'\n', result)

        verify(result)
        for arm in ('own', 'live', *LJ['PRIORS']):
            altered = deepcopy(result)
            altered['rows'][0][arm]['head'] = 'another head with the same totals'
            with self.assertRaisesRegex(ValueError, 'field '+arm):
                verify(altered)
        with self.assertRaises(ValueError):
            verify(dict(result, published=False))


if __name__ == '__main__':
    unittest.main()
