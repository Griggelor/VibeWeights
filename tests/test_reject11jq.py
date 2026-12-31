"""Small verifiable decisions, without CLINC inputs or raw requests."""
import json
from pathlib import Path
import runpy
import unittest

import numpy as np

import reject11jq as runner
from vibeweights import reject11jq as lab

REFERENCE = runpy.run_path(str(Path(__file__).resolve().parents[1]/
                               'docs/evidence/pt11/transfer11ji/verify_jq.py'))


class Decisions(unittest.TestCase):
    def test_equal_level_is_an_indivisible_block(self):
        y = np.array([4, -1])
        self.assertEqual(lab.cutoff(np.array([1, 1]), np.array([4, 4]), y), lab.LIMIT)

    def test_tied_utility_prefers_fewer_false_accepts(self):
        top = np.zeros(4, int)
        labels = np.array([0, -1, 0, -1])
        self.assertEqual(lab.cutoff(np.arange(4, 0, -1), top, labels), 4)

    def test_prefix_optimum_against_exhaustive_search(self):
        r = np.random.default_rng(42)
        for size in range(3, 35):
            values = r.integers(-5, 6, size)
            top = r.integers(0, 5, size)
            labels = r.integers(-1, 5, size)
            labels[:2] = [-1, 0]
            cut = lab.cutoff(values, top, labels)
            self.assertEqual(cut, REFERENCE['choose'](values, labels, top))
            self.assertEqual(cut, lab.cutoff(values[::-1], top[::-1], labels[::-1]))

    def test_missing_group_not_silently_zero(self):
        for labels in (np.zeros(5, int), np.full(5, -1), np.array([0, 1, 2, -1, 150])):
            with self.assertRaises(ValueError):
                lab.cutoff(np.arange(5), np.arange(5), labels)
            with self.assertRaises(ValueError):
                lab.fit(np.zeros((5, 6), int), np.arange(5), labels)

    def test_class_tie_and_topic_boundary(self):
        bank = np.eye(150, lab.D, dtype=np.int64)
        top, f = lab.describe(bank, np.stack([bank[2]+bank[14], bank[2]+bank[15]]))
        self.assertEqual(top.tolist(), [2, 2])
        self.assertEqual(f[:, 1].tolist(), [0, 0])
        self.assertEqual(f[:, 3].tolist(), [707107, 0])

    def test_abstention_preserves_counts(self):
        y = np.array([0, 1, 2, -1, -1])
        top = np.array([0, 1, 17, 0, 0])
        mask = np.array([True, False, True, True, False])
        result = runner.metrics(y, top, mask)
        for k in ('correct', 'lost', 'wrong', 'cross_topic', 'unknown_accepted', 'rejected'):
            self.assertEqual(result[k], 1)
        self.assertEqual(result['empty'], 149)


class Export(unittest.TestCase):
    def setUp(self):
        self.bank = np.eye(150, lab.D, dtype=np.int64)
        self.queries = self.bank[:20]
        self.labels = np.r_[np.arange(10), np.full(10, -1)]
        self.top, features = lab.describe(self.bank, self.queries)
        self.rules = lab.fit(features, self.top, self.labels)
        self.cuts = lab.calibrate(lab.levels(features, self.rules), self.top, self.labels)

    def test_constant_columns_and_packet_round_trip(self):
        packet = lab.pack(self.bank, self.rules, self.cuts)
        top, accept = lab.infer(packet, self.queries)
        np.testing.assert_array_equal(top, self.top)
        self.assertTrue(accept[:, 0].all())
        self.assertFalse(accept[:, 1:].any())

    def test_packet_mutation_and_limits(self):
        raw = lab.pack(self.bank, self.rules, self.cuts)
        for packet in (raw[:-1], raw[:15]+b'XX'+raw[17:], b''):
            with self.assertRaises(ValueError):
                lab.infer(packet, self.queries)
        self.rules[-1, 0] = 10**13
        with self.assertRaises(ValueError):
            lab.pack(self.bank, self.rules, self.cuts)
        for q in (self.queries[:, :-1], self.queries*0, -self.queries):
            with self.assertRaises(ValueError):
                lab.infer(raw, q)

    def test_shifted_foreign_features_and_independent_fit(self):
        rng = np.random.default_rng(523)
        features = rng.integers(0, 100000, (20, 6))
        features[:10, 0] += 500000
        w = lab.fit(features, self.top, self.labels)
        for k, size in enumerate((2, 6), 5):
            expected = REFERENCE['estimate'](features, self.labels, self.top, size)
            np.testing.assert_array_equal(w[k], expected)
        self.assertGreater(w[-1, 0], 0)

    def test_forged_evidence(self):
        result = runner.metrics(self.labels, self.top, self.labels >= 0)
        raw = lambda obj: (json.dumps(obj, sort_keys=True, separators=(',', ':'))+'\n').encode()
        REFERENCE['compare'](raw(result), result)
        for key in result:
            with self.assertRaises(ValueError):
                REFERENCE['compare'](raw({**result, key: False}), result)
