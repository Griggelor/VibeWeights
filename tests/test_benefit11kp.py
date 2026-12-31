"""Small counterexamples to learning from unseen feedback and false consensus."""
from hashlib import sha256
import json
from pathlib import Path
import runpy
import unittest

import numpy as np

import benefit11kp as runner
from vibeweights import benefit11kp as kp, portable11jg as wire

REF = runpy.run_path(str(Path(__file__).resolve().parents[1]/
                         'docs/evidence/pt11/lease11kk/verify_kp.py'))
TASKS = tuple([(0, 1 << k) for k in range(1, 10)] + [(1, 4)])


def packet(gap=2, opinions=(-3, 1), history=kp.EMPTY):
    own = np.zeros((10, 2), int)
    own[:3, 1] = [8, 8, 8-gap]
    def sender(value):
        rows = np.zeros_like(own)
        rows[1, 1] = value
        return wire.encode(b'JG1A', 1, TASKS, rows)
    return kp.encode(own, tuple(map(sender, opinions)), history)


class Benefit(unittest.TestCase):
    def setUp(self):
        self.x = np.array([[0]])

    def test_strict_price_and_tie_breaks(self):
        self.assertEqual(list(kp.masks(kp.EMPTY)), [12, 12, 12])
        counts = ((4, 1), (0, 0), (1, 1), (1, 2))
        self.assertEqual(list(kp.masks(counts)), [5, 0, 3])
        counts = ((2, 1), (0, 0), (0, 2), (1, 0))
        self.assertEqual(list(kp.masks(counts)), [9, 8, 3])

    def test_feedback_too_late_for_current_answer(self):
        chosen = packet()
        stamps = []
        def train(y):
            def observe(signature):
                stamps.append(signature)
                return np.array([y])
            return kp.teach(chosen, self.x, kp.EMPTY, observe)
        a, earlier, proof = train(2)
        b, later, _ = train(0)
        self.assertEqual(stamps, [proof]*2)
        self.assertEqual(earlier.tolist(), [[0, 0, 2, 0, 0, 0, 0]])
        np.testing.assert_array_equal(earlier, later)
        self.assertEqual(a[1], (1, 0))
        self.assertEqual(b[1], (0, 1))
        self.assertEqual(kp.apply(packet(history=a), self.x)[0, 4], 2)
        self.assertEqual(kp.apply(packet(history=b), self.x)[0, 4], 0)
        self.assertEqual(train(9)[0], kp.EMPTY)

    def test_gap_boundary_and_unanimous_damage(self):
        for gap, group in [(2, 3), (3, 2)]:
            p = packet(gap, (-2, -1))
            table, trace, _ = kp.teach(p, self.x, kp.EMPTY, lambda _: np.array([0]))
            self.assertEqual(trace[0, 4], 2)
            self.assertEqual(table[group], (0, 1))
            self.assertEqual(kp.apply(packet(gap, (-2, -1), table), self.x)[0, 4], 0)
            other = kp.apply(packet(5-gap, (-1, -2), table), self.x)[0]
            self.assertEqual(other[4:].tolist(), [2, 2, 0])

    def test_no_intervention_supplies_no_evidence(self):
        for opinions in [(1, 0), (-1, 1), (0,)]:
            table, trace, _ = kp.teach(packet(2, opinions), self.x, kp.EMPTY, lambda _: np.array([0]))
            self.assertEqual(table, kp.EMPTY)
            self.assertFalse(trace.any())

    def test_no_duplicate_consent_or_withdrawn_evidence(self):
        with self.assertRaises(ValueError):
            packet(2, (-2, -2))
        with self.assertRaises(ValueError):
            packet(2, (), ((1, 0),)*4)
        one = kp.apply(packet(2, (-1,)), self.x)[0]
        self.assertEqual(one[1:5].tolist(), [0, 2, 0, 0])
        self.assertFalse(kp.apply(packet(2, ()), self.x).any())

    def test_reject_broken_masks_and_body(self):
        good = packet()
        for gates in (bytes([16, 0, 3]), bytes([1, 3, 0]), bytes([12, 12, 1])):
            altered = good[:4] + gates + good[7:-32]
            with self.assertRaises(ValueError):
                kp.apply(altered + sha256(altered).digest(), self.x)
        for data in (good[:-1], good[1:], good[::-1]):
            with self.assertRaises(ValueError):
                kp.apply(data, self.x)

    def test_reject_feedback_shape_and_foreign_state(self):
        for bad in (np.array([], int), np.array([10]), np.array([-1]),
                    np.array([True]), np.array([2.]), np.array([[0]])):
            with self.assertRaises(ValueError):
                kp.teach(packet(), self.x, kp.EMPTY, lambda _: bad)
        with self.assertRaises(ValueError):
            kp.teach(packet(), self.x, ((1, 0),)*4, lambda _: self.fail('unexpected callback'))
        for bad in [((0, -1),)*4, ((False, 1),)*4, (), ((1,),)*4]:
            with self.assertRaises(ValueError):
                kp.masks(bad)

    def test_external_draws_never_share_examples(self):
        labels = np.tile(np.arange(10), 1000)
        for name in ('fashion', 'kmnist'):
            start = runner.START[name]
            indices = np.array([runner.sample(name, k, labels) for k in range(start, start+8)])
            self.assertEqual(indices.shape, (8, 10, 95))
            self.assertEqual(len(np.unique(indices)), 7600)
            self.assertTrue((labels[indices] == np.arange(10)[None, :, None]).all())

    def test_real_path_reconstructed_from_synthetic_images(self):
        data = np.random.default_rng(349).integers(0, 256, (7840, 196))
        x, y = data[:7800], np.repeat(np.arange(10), 780)
        exam, truth = data[7800:], np.arange(40)%10
        seed = 28210
        school = runner.school('fashion', seed, x, y, exam, truth)
        def record():
            return (json.dumps(school, sort_keys=True, separators=(',', ':'))+'\n').encode()
        block = x[runner.sample('fashion', seed, y)]
        reference = REF['rebuild'](seed, block, exam, truth)
        REF['verify'](record(), reference)
        self.assertEqual(school['transfer'], 16040)
        self.assertEqual(school['after']['bytes']-school['after']['agree_bytes'], 39)
        self.assertEqual(school['none']['bytes'], 7920)
        for obj, key in [(school, 'transfer'), (school['lessons'][3], 'counts'),
                         (school['lessons'][0], 'commit'), (school['refit'][2], 'masks'),
                         (school['single'], 'head'), (school['after']['arms'], 'learned'),
                         (school['none'], 'trace')]:
            before, obj[key] = obj[key], False
            with self.assertRaisesRegex(ValueError, key):
                REF['verify'](record(), reference)
            obj[key] = before
        REF['verify'](record(), reference)

    def test_future_lessons_and_exam_labels_cannot_rewrite_commitments(self):
        x = np.random.default_rng(358).integers(0, 256, (1000, 12))
        y = np.repeat(np.arange(10), 95)
        truth = np.arange(50)%10
        args = ('uci', 28206)
        first = runner.school(*args, x[:950], y, x[950:], truth)
        second = runner.school(*args, x[:950], y, x[950:], (truth+1)%10)
        for field in ('lessons', 'refit', 'packets'):
            self.assertEqual(first[field], second[field])
        for state in ('before', 'after', 'single', 'none'):
            for field in ('head', 'trace', 'masks'):
                self.assertEqual(first[state][field], second[state][field])
        ids = runner.sample(*args, y)
        x[ids[0][-1], 0] ^= 127
        later = runner.school(*args, x[:950], y, x[950:], truth)
        for field in ('lessons', 'refit'):
            self.assertEqual(first[field][:-1], later[field][:-1])
        self.assertEqual(first['before'], later['before'])
        self.assertNotEqual(first['none']['head'], later['none']['head'])
