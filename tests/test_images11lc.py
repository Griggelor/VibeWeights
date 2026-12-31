"""Fresh reservations, paid vote accounting, tie boundaries and deployment parity."""
import json
from pathlib import Path
import runpy
import unittest

import numpy as np

import images11lc as lc


REF = runpy.run_path(str(Path(__file__).resolve().parents[1]/
                         'docs/evidence/pt11/peer11kx/check_lc.py'))


def example(left, right, order=(0, 1, 2)):
    own = np.zeros((10, 2), dtype=int)
    own[list(order), 1] = [9, 8, 7]
    tasks = tuple([(0, 1 << k) for k in range(1, 10)] + [(1, 4)])
    packets = []
    for i, decision in enumerate((left, right)):
        bank = np.zeros_like(own)
        bank[0, 1] = 4 if i else -4
        bank[1, 1] = decision
        packets.append(lc.wire.encode(b'JG1A', 1, tasks, bank))
    return lc.kp.ke.encode(own, tuple(packets), (0, 0))


class ImagePanel(unittest.TestCase):
    def test_reserved_positions_on_permuted_labels(self):
        y = np.random.default_rng(42).permutation(np.arange(60000)%10)
        for name, lo, hi in [('fashion', 1740, 1808), ('kmnist', 1722, 1819)]:
            sizes, ids = lc.reserve(name, y)
            self.assertEqual((min(sizes), max(sizes)), (lo, hi))
            self.assertEqual(len(np.unique(ids)), 15600)
            self.assertTrue(np.all(y[ids] == np.arange(10)[None, :, None]))
            other, slots = REF['recover'](name, y)
            self.assertEqual(sizes, other)
            np.testing.assert_array_equal(ids, slots)

    def test_reject_missing_class_and_unknown_input(self):
        y = np.arange(60000)%10
        with self.assertRaises(ValueError):
            lc.reserve('new', y)
        y[0] = 1
        with self.assertRaises(ValueError):
            lc.reserve('fashion', y)

    def test_approval_and_veto_costs(self):
        x = np.zeros((1, 1), dtype=int)
        for a, b, result, votes in [(0, -7, 0, 0), (-7, 0, 0, 1), (-1, -2, 2, 1)]:
            packet = example(a, b)
            answer, work = lc.selective(packet, x)
            self.assertEqual(answer.tolist(), [result])
            self.assertEqual(work, dict(local=10, first=2, left=1, right=votes))
            np.testing.assert_array_equal(answer, lc.kp.ke.apply(packet, x)[:, 7])

    def test_no_paid_pair_and_reverse_tie(self):
        x = np.zeros((1, 1), dtype=int)
        answer, work = lc.selective(example(1, 1, (5, 6, 7)), x)
        self.assertEqual(answer.tolist(), [5])
        self.assertEqual(sum(work.values()), 10)
        answer, work = lc.selective(example(0, 0, (2, 4, 0)), x)
        self.assertEqual(answer.tolist(), [0])
        self.assertEqual(work, dict(local=10, first=0, left=1, right=1))

    def test_damaged_packet_and_copied_voter(self):
        x = np.zeros((1, 1), dtype=int)
        good = example(3, -4)
        own, tasks, banks, _, _ = lc.kp.ke.decode(good)
        offer = lc.wire.encode(b'JG1A', 1, tasks, banks[0])
        for bad in (good[:-1], lc.kp.ke.encode(own, (offer, offer), (0, 0)),
                    lc.kp.ke.encode(own, (offer,), (0, 0))):
            with self.assertRaises(ValueError):
                lc.selective(bad, x)

    def test_full_school_isolated_and_counterfactual(self):
        block = np.random.default_rng(16).integers(0, 256, (10, 195, 196), dtype='u1')
        actual = lc.school(28400, block)
        expected = REF['reconstruct'](28400, block)
        def record():
            return (json.dumps(actual, sort_keys=True, separators=(',', ':'))+'\n').encode()
        REF['verify'](record(), expected)
        self.assertLess(sum(actual['selective'].values()), actual['dots'][1])
        self.assertEqual(actual['sizes'], [7920, 15830, 23859, 23898])
        self.assertEqual(actual['transfer'], 16040)
        actual['selective']['right'] += 1
        with self.assertRaises(ValueError):
            REF['verify'](record(), expected)
        # Permuting only the exam labels by class may not change training or purchases.
        block[:, 95:] = np.roll(block[:, 95:], 1, axis=0)
        changed = lc.school(28400, block)
        self.assertNotEqual(actual['trace'], changed['trace'])
        for key in ('heads', 'tasks', 'packets', 'commits'):
            self.assertEqual(actual[key], changed[key])


if __name__ == '__main__':
    unittest.main()
