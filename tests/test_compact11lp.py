"""Lossless signed moments through transfer, restart, growth and withdrawal."""
from io import BytesIO
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from scripts import compact11lp as experiment
from vibeweights import compact11lp as lp, prior11lg as lg


def school():
    x = np.eye(3, 43, dtype=np.int16)[:, None].repeat(26, axis=1) * 1024
    for t in range(10):
        x[:, 6+2*t:8+2*t, t+3] = 100 + t
    bank = np.eye(3, 43, k=40, dtype=np.int32) * 32768
    impulse = lg.impulse(x[:, :6], bank, np.arange(3))
    # Feature 42 appears exclusively in the last track, with a negative sign.
    positive = impulse.copy()
    positive[42] = 0
    return x, np.stack((np.zeros_like(impulse), positive, -impulse), axis=1)


def pack(fields, *, rebind=False):
    fields = fields.copy()
    if rebind:
        count, energy = fields.pop('meta')[:2].tolist()
        fields['meta'] = lg.le.bind(count, energy, **fields)
    buf = BytesIO()
    np.savez(buf, **fields)
    return buf.getvalue()


class CompactSignedTests(unittest.TestCase):
    def setUp(self):
        self.x, self.terms = school()
        self.student = lg.Student.start(self.x[:, :6], self.terms)
        self.packet = lp.dump(self.student)
        with np.load(BytesIO(self.packet), allow_pickle=False) as data:
            self.fields = dict(data)

    def test_feature_seen_by_last_track_only(self):
        self.assertEqual(self.fields['factor'].shape, (18, 3))
        self.assertEqual(self.fields['signed'].shape, (6, 3, 3))
        state = lp.load(self.packet)
        self.assertEqual(state.heads()[:, 2, 42].tolist(), [0, 0, -14654])
        self.assertEqual(state.heads()[:, 0, 40].tolist(), [0, 14654, -14654])
        self.assertFalse(state.signed.flags.writeable)
        self.assertFalse(state.factor.flags.writeable)
        # Reproduces the effect of using just LH's local mask.
        erased = self.student.signed.copy()
        erased[~self.student.factor.any(axis=0)] = 0
        broken = lg.Student(state.count, state.energy, state.factor, erased)
        self.assertEqual(broken.heads()[2, 2, 42], 0)

    def test_independent_hard_track_and_growth_past_width(self):
        hard = lg.Student.start(self.x[:, :6], self.terms[:, :1].copy())
        full, resumed = self.student, lp.load(self.packet)
        for t in range(11):
            with self.subTest(step=t):
                self.assertEqual(resumed.dump(), full.dump())
                self.assertEqual(resumed.heads().tobytes(), full.heads().tobytes())
                clean = lp.load(lp.dump(resumed.withdraw()))
                self.assertEqual(clean.dump(), hard.dump())
                self.assertEqual(clean.heads().tobytes(), hard.heads().tobytes())
                self.assertFalse(clean.signed[42].any())
                self.assertEqual(len(resumed.factor), min(18 + t*6, 43))
                if t < 10:
                    lesson = self.x[:, 6+2*t:8+2*t]
                    hard, full = hard.advance(lesson), full.advance(lesson)
                    resumed = lp.load(lp.dump(resumed.advance(lesson)))

    def test_donor_feature_becomes_local_before_withdrawal(self):
        lesson = self.x[:, 6:8].copy()
        lesson[2, :, 42] = 512
        state = lp.load(lp.dump(lp.load(self.packet).advance(lesson)))
        self.assertEqual(state.signed[42, 0, 2], 1024.)
        self.assertLess(state.signed[42, 2, 2], 1024.)
        clean = lp.load(lp.dump(state.withdraw()))
        own = lg.Student.start(self.x[:, :6], self.terms[:, :1].copy()).advance(lesson)
        self.assertEqual(clean.dump(), own.dump())
        self.assertGreater(clean.heads()[0, 2, 42], 0)

    def test_bit_preservation_and_order(self):
        f, b = map(np.asfortranarray, [self.student.factor.copy(), self.student.signed.copy()])
        f[0, 13], b[14, 1, 0], b[15, 2, 1] = -0., -0., np.nextafter(0., 1.)
        state = lg.Student(self.student.count, self.student.energy, f, b)
        raw = lp.dump(state)
        self.assertEqual(lp.load(raw).dump(), state.dump())
        self.assertEqual(lp.dump(lp.load(raw)), raw)

    def test_every_field_bound_including_donor_order_and_mask_positions(self):
        for name, value in self.fields.items():
            changed = value.copy()
            changed.flat[0] += 1
            if name == 'signed':
                changed = value[:, [0, 2, 1]]
            if name == 'masks':
                changed = value.copy()
                changed[1, -1] ^= 0x30
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'binding'):
                lp.load(pack(self.fields | {name: changed}))

    def test_rebound_invalid_layout_or_semantics(self):
        def changed_mask(row, index, bit):
            masks = self.fields['masks'].copy()
            masks[row, index] ^= bit
            return masks

        bad = self.fields['signed'].copy()
        bad[-1] = 0
        fractional = self.fields['signed'].copy()
        fractional[0, 0, 0] += 0.25
        for key, value in [('layout', np.array([2, 43, 0, 0], dtype='<i8')),
                           ('layout', np.array([1, 43, 0, 3], dtype='<i8')),
                           ('masks', changed_mask(1, -1, 1)),
                           ('masks', changed_mask(1, 0, 128)),
                           ('masks', self.fields['masks'][:, :-1]),
                           ('factor', self.fields['factor'][:-1]),
                           ('signed', self.fields['signed'].astype('f4')),
                           ('signed', bad), ('signed', fractional), ('extra', np.array([1]))]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                lp.load(pack(self.fields | {key: value}, rebind=True))
        with self.assertRaises(ValueError):
            lp.load(self.student.dump())

    def test_isolated_restart_without_bank_or_lessons(self):
        script = """
import sys
sys.path.insert(0, sys.argv[1])
from vibeweights.compact11lp import load
s = load(sys.stdin.buffer.read())
sys.stdout.buffer.write(s.heads().tobytes() + s.withdraw().dump())
"""
        with TemporaryDirectory() as work:
            result = subprocess.run([sys.executable, '-I', '-B', '-W', 'error', '-c', script,
                                     str(Path(lp.__file__).resolve().parents[1])],
                                    input=self.packet, cwd=work, capture_output=True,
                                    timeout=30, check=True)
        self.assertEqual(result.stdout, self.student.heads().tobytes() + self.student.withdraw().dump())

    def test_real_controls_and_saturation(self):
        rows = experiment.measure(*experiment.stream(61, False), repeats=1)
        self.assertEqual(len(rows), 11)
        self.assertEqual([r['rank'] for r in rows], [min(r['examples'], 61) for r in rows])
        self.assertEqual(set(experiment.summary(rows)), {'lg', 'deflate', 'lp', 'replay'})
        self.assertGreater(rows[-1]['bytes']['lp'], rows[-1]['bytes']['deflate'])
        x, terms = experiment.stream(2048, True)
        sparse = lg.Student.start(x[:, :6], terms)
        self.assertLess(len(lp.dump(sparse)), len(experiment._compressed(sparse)))
