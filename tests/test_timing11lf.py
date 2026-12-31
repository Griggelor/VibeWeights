"""Costs, output identity, archive binding and measurement guards for LF."""
import json
from unittest import TestCase
from unittest.mock import patch

import numpy as np

import timing11lf as lf


def packet(order=(0, 1, 2), votes=(-1, -2)):
    own = np.zeros((10, 2), dtype=np.int64)
    own[list(order), -1] = [9, 8, 7]
    pairs = tuple([(0, 1 << k) for k in range(1, 10)] + [(1, 4)])
    offers = []
    for i, vote in enumerate(votes):
        rows = np.zeros_like(own)
        rows[0, -1] = 4 if i else -4
        rows[1, -1] = vote
        offers.append(lf.lc.wire.encode(b'JG1A', 1, pairs, rows))
    return lf.lc.kp.ke.encode(own, tuple(offers), (0, 0))


class Timing(TestCase):
    def test_vote_signs_ties_and_stage_work(self):
        images = np.zeros((32, 1), dtype=np.uint8)
        cases = [(packet(), 2, (320, 64, 32, 32)),
                 (packet(votes=(0, -2)), 0, (320, 64, 32, 0)),
                 (packet(votes=(-2, 0)), 0, (320, 64, 32, 32)),
                 (packet((2, 4, 0), (0, 0)), 0, (320, 0, 32, 32)),
                 (packet((5, 6, 7)), 5, (320, 0, 0, 0))]
        for head, winner, counts in cases:
            for name, method in lf.METHODS.items():
                answer, work = method(head, images)
                self.assertEqual(answer.tolist(), [winner]*len(images))
                self.assertEqual(work, counts if name in ('grouped', 'scalar') else (960,))

    def test_dispatch_does_not_evaluate_rejected_second_votes(self):
        images = np.zeros((32, 1), dtype=np.uint8)
        with patch.object(lf, '_margins', wraps=lf._margins) as count:
            lf.grouped(packet(votes=(0, -2)), images)
        self.assertEqual([len(c.args[2]) for c in count.call_args_list], [32, 32, 32, 0])

    def test_corrupt_or_duplicate_bank(self):
        valid = packet()
        own, tasks, banks, _, _ = lf.lc.kp.ke.decode(valid)
        same = lf.lc.wire.encode(b'JG1A', 1, tasks, banks[0])
        copy = lf.lc.kp.ke.encode(own, (same, same), (0, 0))
        for bad in (copy, valid[:-1]):
            for apply in (lf.dense, lf.grouped):
                with self.assertRaises(ValueError):
                    apply(bad, np.zeros((1, 1), dtype=int))

    def test_counters_answers_and_tail_batch(self):
        head = packet()
        x = np.zeros((33, 1), dtype=np.int64)
        labels, work = lf.scalar(head, x)
        school = (head, x, labels, work)
        report = lf.benchmark([school], 32)
        self.assertEqual(report['calls'], 2)
        for metrics in report['results'].values():
            self.assertEqual(len(metrics['ns']), 8)
            self.assertGreater(metrics['peak_bytes'], 0)
            self.assertLessEqual(metrics['q1_ns'], metrics['median_ns'])
            self.assertLessEqual(metrics['median_ns'], metrics['q3_ns'])
        with self.assertRaises(ArithmeticError):
            lf.measure(lf.grouped, (head, x, labels, (330, 66, 33, 32)), 32)
        wrong = labels.copy()
        wrong[-1] = 0
        with self.assertRaises(ArithmeticError):
            lf.measure(lf.grouped, (head, x, wrong, work), 32)

    def test_complete_replay_and_permuted_batches(self):
        rng = np.random.default_rng(42)
        block = rng.integers(0, 256, (10, 195, 196), dtype='u1')
        record = lf.lc.school(28400, block)
        school = lf.restore(28400, block, record)
        packet_bytes, images, answers, costs = school
        order = rng.permutation(len(images))
        for apply in lf.METHODS.values():
            lf.measure(apply, school, 32)
            lf.measure(apply, (packet_bytes, images[order], answers[order], costs), 1000)
        record['heads'][2] = 'unrelated'
        with self.assertRaises(ValueError):
            lf.restore(28400, block, record)

    def test_lc_archive_binding(self):
        for name, digest in lf.PINS.items():
            raw = (lf.ARCHIVE/f'lc_{name}.json').read_bytes()
            self.assertEqual(lf.lc.stamp(raw), digest)
            self.assertEqual(len(json.loads(raw)['schools']), 8)
