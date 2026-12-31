"""Lossless LE storage, sparse growth, retirement, and an isolated continuation."""
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from scripts import compact11lh as run
from vibeweights.compact11lh import Compact, State, dump, load
from vibeweights.intent11jo import ridge, unit


def school():
    x = np.zeros((3, 26, 43), dtype=np.int16)
    for i in range(3):
        x[i, :, 3*i+4] = 100
    for t in range(10):
        x[:, 6+2*t:8+2*t, 42-2*t] = 17 + 3*t
    x[:, -2:, 0] = 11
    teacher = np.roll(unit(ridge(x[:, :2])), 1, axis=0)
    return x, State.start(x[:, :6], teacher[None])


class CompactTests(unittest.TestCase):
    def test_swapped_tracks_are_not_a_local_withdrawal(self):
        block = np.eye(2,3,dtype=int)[:,None].repeat(6,axis=1)
        state = State.start(block,(32768*block[::-1,0])[None])
        packet,field,reader = dump(Compact.from_state(state)),'moments',load
        with np.load(BytesIO(packet),allow_pickle=False) as data:
            fields = dict(data)
        self.assertFalse(np.array_equal(fields[field][:,0],fields[field][:,1]))
        fields[field] = fields[field][:,::-1]
        bad = BytesIO()
        np.savez(bad,**fields)
        with self.assertRaisesRegex(ValueError,'binding'):
            reader(bad.getvalue())

    def test_growth_preserves_positions_and_statistics(self):
        x, full = school()
        thin = Compact.from_state(full)
        self.assertEqual(thin.factor.shape, (18, 3))
        self.assertEqual(thin.moments.shape, (3, 2, 3))
        for t in range(11):
            n = 6+2*t
            if t:
                full = full.advance(x[:, n-2:n])
                thin = thin.advance(x[:, n-2:n])
            thin = load(dump(thin, compressed=bool(t % 2)))
            np.testing.assert_array_equal(thin.mask, x[:, :n].any(axis=(0, 1)))
            self.assertEqual(thin.expand().dump(), full.dump())
            self.assertEqual(thin.expand().heads().tobytes(), full.heads().tobytes())
        self.assertEqual(thin.factor.shape, (43, 14))

    def test_no_aliases_or_teacher_in_hard_track(self):
        x, full = school()
        thin = Compact.from_state(full)
        clean = thin.withdraw()
        self.assertEqual(clean.moments.shape[1], 1)
        for key in ('mask', 'moments', 'factor'):
            self.assertFalse(np.shares_memory(getattr(thin, key), getattr(clean, key)))
        thin.moments[:] = 0
        self.assertEqual(clean.expand().dump(), full.dump(single=True))
        for n in range(8, 27, 2):
            clean = clean.advance(x[:, n-2:n])
            np.testing.assert_array_equal(clean.expand().heads()[0], unit(ridge(x[:, :n])))

    def test_orphan_factor_or_moment_fails(self):
        _, s = school()
        b = s.moments.copy()
        b[0, :, 0] = 1  # valid mass across all tracks but an absent feature
        with self.assertRaisesRegex(ValueError, 'zero columns'):
            Compact.from_state(State(s.count, s.energy, s.factor, b))
        f = s.factor.copy()
        f[0, 0] = np.nextafter(0., 1.)
        with self.assertRaisesRegex(ValueError, 'zero columns'):
            Compact.from_state(State(s.count, s.energy, f, s.moments))
        f = s.factor.copy()
        f[0, 0] = -0.
        with self.assertRaisesRegex(ValueError, 'zero columns'):
            Compact.from_state(State(s.count, s.energy, f, s.moments))

    def test_archive_rejects_bad_shapes_mask_and_metadata(self):
        _, s = school()
        raw = dump(Compact.from_state(s))
        with np.load(BytesIO(raw), allow_pickle=False) as data:
            fields = dict(data)
        bad = fields['mask'].copy()
        bad[-1] |= 1
        for key, value in (('mask', bad), ('mask', fields['mask'][:-1]),
                           ('layout', np.array([3, 43])), ('meta', np.array([1., 1.])),
                           ('moments', fields['moments'][:1]), ('factor', fields['factor'][:-1]),
                           ('teacher', np.ones(3))):
            buf = BytesIO()
            np.savez(buf, **(fields | {key: value}))
            with self.assertRaises(ValueError):
                load(buf.getvalue())

    def test_equal_compression_settings_and_dense_cost(self):
        x, s = school()
        self.assertEqual(dump(s, compressed=False), s.dump())
        self.assertEqual(State.load(dump(s)).dump(), s.dump())
        sizes = run.measure(s)
        self.assertLess(sizes['compact_npz'], sizes['npz'])
        x[:, :6] += 1
        dense = State.start(x[:, :6], np.zeros((1, 3, 43), dtype=int))
        sizes = run.measure(dense)
        self.assertGreater(sizes['compact_npz'], sizes['npz'])
        totals = run.aggregate([sizes, sizes])
        self.assertEqual(totals['bytes']['compressed_npz'], 2 * len(dump(dense)))

    def test_later_lesson_does_not_change_previous_restarts(self):
        x, full = school()
        packet = dump(Compact.from_state(full))
        first = run.detached(packet, x[:, 6:])
        x[:, -2:] = x[::-1, -2:].copy()
        second = run.detached(packet, x[:, 6:])
        self.assertEqual(first[:-1], second[:-1])
        self.assertNotEqual(first[-1][-1], second[-1][-1])

    def test_real_measurement_and_false_witness(self):
        rng = np.random.default_rng(745)
        examples = rng.integers(0, 100, (16, 36, 2048), dtype='i2')
        examples[:, :, 320:] = 0
        _, local, _, banks = next(run.kl.prepare(examples, 28100))
        sizes = run.evaluate(local, banks)
        for row in sizes:
            self.assertEqual(row['active'], 320)
            self.assertLess(row['shared']['compact_npz'], row['shared']['npz'])
        with patch.object(run, 'detached', return_value=[['x', 'y', 'z']]*11):
            with self.assertRaisesRegex(ArithmeticError, 'withdrawal mismatch'):
                run.evaluate(local, banks)

    def test_bad_inventory(self):
        with TemporaryDirectory() as work:
            (Path(work) / 'kl.json').write_bytes(b'{}')
            with self.assertRaisesRegex(ValueError, 'KL reference'):
                run.run(work)
