"""Revisions, immutable LG transfers and a from-scratch primal ridge oracle."""
from io import BytesIO
from itertools import permutations
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np

from vibeweights import prior11lg as lg
from vibeweights.upgrades11lo import Ledger, Upgrade


SPACE = 'toy-v1/abc'


def primal(block, shift):
    """Refit from all examples without using the LG factor, solver or heads."""
    c, n, d = block.shape
    x = block.reshape(-1, d).astype(float)
    y = np.eye(c).repeat(n, axis=0)
    gram = x.T @ x
    weights = np.linalg.solve(gram + np.eye(d) * np.trace(gram) / len(x), x.T @ y + shift)
    q = np.rint(weights.T * 1e9)
    norm = np.sqrt(np.sum(q*q, axis=1, keepdims=True))
    return np.rint(32768*q / np.where(norm == 0, 1, norm)).astype('i8')


class Upgrades(TestCase):
    def setUp(self):
        self.x = np.random.default_rng(763).integers(0, 100, (3, 26, 13), dtype='i2')
        self.x[:, :, 9:] = 0  # donor-only directions throughout local learning
        block = self.x[:, :6]
        bank = np.eye(3, 13, k=9, dtype='i8') * 32768
        self.a = lg.impulse(block, bank, np.array([0, 1, -1]))
        self.b = lg.impulse(block, -bank, np.array([-1, 0, 2]))
        self.left = Upgrade('a', 1, self.a)
        self.right = Upgrade('b', 1, self.b)
        self.base = Ledger.start(block, SPACE)

    def test_partial_overlap_and_independent_primal_at_all_eleven_steps(self):
        state = self.base.apply(self.right, SPACE).apply(self.left, SPACE)
        self.assertEqual(state.active, (self.left, self.right))
        both = self.a + self.b
        for n in range(6, 27, 2):
            if n > 6:
                state = state.advance(self.x[:, n-2:n])
            seen = self.x[:, :n]
            mixed = state.student()
            hard, upgraded = mixed.heads()
            np.testing.assert_array_equal(hard, primal(seen, 0))
            np.testing.assert_array_equal(upgraded, primal(seen, both))
            np.testing.assert_array_equal(mixed.signed[:, 0], seen.sum(axis=1).T)
            self.assertTrue(upgraded[1, 9] and upgraded[1, 10])
            self.assertFalse(hard[:, 9:].any())
            self.assertEqual(state.local.dump(), mixed.withdraw().dump())
            for removed, keep in [('a', self.b), ('b', self.a)]:
                rest = state.revoke(removed).student()
                np.testing.assert_array_equal(rest.heads()[1], primal(seen, keep))
                np.testing.assert_array_equal(rest.signed[:, 1], seen.sum(axis=1).T + keep)
            self.assertEqual(state.revoke('b').revoke('a').local.dump(), state.local.dump())

    def test_revision_and_late_revocation_equal_complete_replay(self):
        state = self.base.apply(self.left, SPACE)
        fresh = Upgrade('a', 2, -self.a)
        for n in range(6, 26, 2):
            state = state.advance(self.x[:, n:n+2])
            if n == 10:
                state = state.apply(self.right, SPACE)
            if n == 16:
                state = state.apply(fresh, SPACE)
        np.testing.assert_array_equal(state.student().heads()[1], primal(self.x, self.b-self.a))
        for removed, other in [('a', self.right), ('b', fresh)]:
            rebuilt = Ledger.start(self.x[:, :6], SPACE).apply(other, SPACE)
            for batch in np.split(self.x[:, 6:], 10, axis=1):
                rebuilt = rebuilt.advance(batch)
            rest = state.revoke(removed)
            self.assertEqual(rest.active, (other,))
            self.assertEqual(rest.student().dump(), rebuilt.student().dump())
            self.assertEqual(rest.revoke(other.origin).student().dump(),
                             rebuilt.revoke(other.origin).student().dump())

    def test_repeat_copy_overlap_and_zero_signs(self):
        state = self.base.apply(self.left, SPACE)
        clone = np.asfortranarray(self.a)
        clone[clone == 0] = -0.0
        self.assertIs(state, state.apply(Upgrade('a', 1, clone), SPACE))
        alias = Upgrade('alias', 3, clone)
        copied = state.apply(alias, SPACE)
        expected = state.student().dump()
        self.assertEqual(copied.student().dump(), expected)
        for key in ('alias', 'a'):
            self.assertEqual(copied.revoke(key).student().dump(), expected)
        self.assertEqual(copied.revoke('a').revoke('alias').student().dump(),
                         self.base.student().dump())
        different = self.a.copy()
        different[:, 0] = 0  # Partial overlap does not establish common provenance.
        mixed = state.apply(Upgrade('c', 1, different), SPACE).student()
        np.testing.assert_array_equal(mixed.signed[:, 1], mixed.signed[:, 0] + (self.a + different))

    def test_lost_low_bits_do_not_corrupt_a_remaining_source(self):
        # Even canonical ordinary summation loses this donor-only coordinate.
        pieces = []
        for origin, value in zip('abc', (1., 2.**-60, -1.), strict=True):
            term = np.zeros_like(self.a)
            term[12, 0] = value
            pieces.append(Upgrade(origin, 1, term))
        for order in permutations(pieces):
            state = self.base
            for upgrade in order:
                state = state.apply(upgrade, SPACE)
            self.assertEqual(state.student().signed[12, 1, 0], 2.**-60)
            self.assertEqual(state.revoke('a').revoke('c').student().signed[12, 1, 0], 2.**-60)

    def test_no_revival_or_revision_conflict(self):
        new = Upgrade('a', 2, -self.a)
        state = self.base.apply(new, SPACE)
        gone = state.revoke('a').advance(self.x[:, 6:8])
        self.assertIs(gone.revoke('a'), gone)
        for target in (state, gone):
            for bad in (self.left, Upgrade('a', 2, self.b)):
                with self.assertRaisesRegex(ValueError, 'revision'):
                    target.apply(bad, SPACE)
        with self.assertRaisesRegex(ValueError, 'revision'):
            gone.apply(new, SPACE)
        with self.assertRaisesRegex(ValueError, 'unknown'):
            gone.revoke('typo')
        fresh = gone.apply(Upgrade('a', 3, self.b), SPACE)
        np.testing.assert_array_equal(fresh.student().heads()[1], primal(self.x[:, :8], self.b))

    def test_input_and_export_mutations_leave_prior_states_unchanged(self):
        first = self.base.apply(self.left, SPACE)
        old = first.student().dump()
        self.a[:] = 0
        self.x[:, :6] = 0
        with self.assertRaises(ValueError):
            first.active[0].delta.setflags(write=True)
        first.active[0].delta.shape = (39,)
        for detached in [first.local, first.student()]:
            for arr in (detached.factor, detached.signed):
                arr.setflags(write=True)
                arr[:] = 0
        later = first.advance(self.x[:, 6:8]).revoke('a')
        self.assertEqual(first.student().dump(), old)
        self.assertEqual(lg.Student.load(old).dump(), old)
        self.assertTrue((lg.Student.load(old).heads()[1, :, 9:] != 0).any())
        self.assertFalse(later.student().heads()[1, :, 9:].any())

    def test_detached_lg_student_without_ledger_or_donors(self):
        mixed = self.base.apply(self.left, SPACE).apply(self.right, SPACE).student()
        payload = BytesIO()
        np.savez(payload, state=np.frombuffer(mixed.dump(), dtype='u1'), lessons=self.x[:, 6:])
        with TemporaryDirectory() as work:
            # Only LG and its LE dependency are available to the isolated worker.
            for module in (lg, lg.le):
                source = Path(module.__file__)
                (Path(work) / source.name).write_bytes(source.read_bytes())
            result = subprocess.run([sys.executable, '-I', '-B', '-W', 'error', 'prior11lg.py'],
                                    cwd=work, input=payload.getvalue(), capture_output=True,
                                    check=True, timeout=30)
        history = np.load(BytesIO(result.stdout), allow_pickle=False)
        self.assertEqual(history.shape, (11, 2, 3, 13))
        for index, pair in enumerate(history):
            block = self.x[:, :6+2*index]
            np.testing.assert_array_equal(pair[0], primal(block, 0))
            np.testing.assert_array_equal(pair[1], primal(block, self.a+self.b))

    def test_detach_local_constructor_inputs(self):
        own = self.base.local
        state = Ledger(own, SPACE, (self.left,))
        before = state.student().dump()
        own.signed.setflags(write=True)
        own.signed[0, 0, 0] += 1
        self.assertEqual(state.student().dump(), before)

    def test_bad_inventory_or_wrong_space(self):
        with self.assertRaisesRegex(ValueError, 'space'):
            self.base.apply(self.left, 'toy-v1/acb')
        with self.assertRaisesRegex(ValueError, 'incompatible'):
            self.base.apply(Upgrade('a', 1, self.a[:-1]), SPACE)
        with self.assertRaises(ValueError):
            Ledger(self.base.student(), SPACE)
        for active in [(self.right, self.left), (self.left, self.left), [self.left]]:
            with self.assertRaises(ValueError):
                Ledger(self.base.local, SPACE, active)
        with self.assertRaises(ValueError):
            Ledger(self.base.local, SPACE, (self.left,), (('a', 2),))
        with self.assertRaises(ValueError):
            self.base.advance(self.x[:, 6:8, :-1])

    def test_reject_invalid_impulses_and_identifiers(self):
        for bad in [self.a.tolist(), self.a.astype('f4'), self.a[:, :1], self.a[:0],
                    self.a[:, None], np.full_like(self.a, np.inf), np.full_like(self.a, np.nan),
                    np.full_like(self.a, np.finfo(float).max), np.full_like(self.a, 1000.)]:
            with self.assertRaises(ValueError):
                Upgrade('a', 1, bad)
        for name, version in [('', 1), (' a', 1), (None, 1), ('a', 0), ('a', True), ('a', 1.)]:
            with self.assertRaises(ValueError):
                Upgrade(name, version, self.a)
