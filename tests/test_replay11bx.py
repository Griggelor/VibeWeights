from unittest import TestCase
import numpy as np
from replay11bx import normalized
import support11cd as cd
import separate11bz as bz
from subspace11ca import partners


class Bench(TestCase):
    def test_only_times_are_skipped(self):
        item = {'one': {'speed_target': True, 'median_cpu_ns': 900, 'rows': [
            {'median_cpu_ns': 123, 'journal_bytes': 4000, 'losses_before_B': 7}]}}
        expected = normalized('receipt11bx', item)
        item['one']['rows'][0]['median_cpu_ns'] = 9999
        self.assertEqual(normalized('receipt11bx', item), expected)
        item['one']['speed_target'] = False
        self.assertNotEqual(normalized('receipt11bx', item), expected)
        item['one']['speed_target'] = True
        item['one']['rows'][0]['losses_before_B'] += 1
        self.assertNotEqual(normalized('receipt11bx', item), expected)
        with self.assertRaises(ValueError):
            normalized('unknown', {})

    def test_nested_calibration_sets_and_fixed_partners(self):
        for seed in cd.SEEDS:
            facts, held, _, _ = bz.world(seed)
            cal, test = cd.blocks(facts, held, np.random.default_rng(seed))
            np.testing.assert_array_equal(np.sort(np.r_[cal, test]), np.arange(96))
            for block in (cal[:12], cal, test):
                pairs = 4*facts[block]+held[block]
                _, freq = np.unique(pairs, return_counts=True)
                np.testing.assert_array_equal(freq, np.full(12, len(block)//12))
            for perm in cd.cc.ALL:
                short = partners(facts[cal[:12]], perm)
                long = partners(facts[cal], perm)
                np.testing.assert_array_equal(short, long[:12])
