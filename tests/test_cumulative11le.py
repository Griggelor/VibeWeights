"""Small primal oracle, difficult ranks, teacher removal and end-to-end LE checks."""
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from scripts import cumulative11le as study
from vibeweights.cumulative11le import State
from vibeweights.intent11jo import ridge, unit


class Cumulative(unittest.TestCase):
    def setUp(self):
        self.x = np.random.default_rng(692).integers(0, 100, (3, 26, 41), dtype='i2')
        self.own = unit(ridge(self.x[:, :2]))

    def test_swapped_tracks_are_not_a_local_withdrawal(self):
        block = np.eye(2,3,dtype=int)[:,None].repeat(6,axis=1)
        state = State.start(block, (32768*block[::-1,0])[None])
        packet,field,reader = state.dump(),'moments',State.load
        with np.load(BytesIO(packet),allow_pickle=False) as data:
            fields = dict(data)
        self.assertFalse(np.array_equal(fields[field][:,0],fields[field][:,1]))
        fields[field] = fields[field][:,::-1]
        bad = BytesIO()
        np.savez(bad,**fields)
        with self.assertRaisesRegex(ValueError,'binding'):
            reader(bad.getvalue())

    def test_changing_penalty_and_gram(self):
        for d in (4, 41):
            x = self.x[:, :, :d].copy()
            x[:, 6:] *= 10
            x[:, :, -1] = x[:, :, 0]  # deliberately rank-deficient
            state = State.start(x[:, :6], np.empty((0, 3, d), dtype=int))
            for n in range(6, 27, 2):
                if n != 6:
                    state = state.advance(x[:, n-2:n])
                seen = x[:, :n].reshape(-1, d).astype(float)
                np.testing.assert_allclose(state.factor.T @ state.factor, seen.T @ seen, atol=1e-6)
                np.testing.assert_array_equal(state.moments[:, 0], x[:, :n].sum(axis=1).T)
                self.assertEqual(state.count, n*3)
                self.assertEqual(state.energy, int((seen*seen).sum()))
                np.testing.assert_array_equal(state.heads()[0], unit(ridge(x[:, :n])))

    def test_known_soft_result_and_zero_fallback(self):
        x = np.eye(2, 3, dtype=int)[:, None].repeat(8, axis=1)
        teacher = 32768 * x[::-1, 0]
        s = State.start(x[:, :6], np.stack([teacher, -teacher]))
        # Initial class sums 4:2. A new pair with hard labels gives 6:2.
        np.testing.assert_array_equal(s.moments[:, 1], [[4, 2], [2, 4], [0, 0]])
        np.testing.assert_array_equal(s.heads()[0], s.heads()[2])
        teacher[:] = 0
        s = s.advance(x[:, 6:])
        np.testing.assert_array_equal(s.moments[:, 1], [[6, 2], [2, 6], [0, 0]])
        np.testing.assert_array_equal(s.heads()[1], [[31086, 10362, 0], [10362, 31086, 0]])

    def test_primal_oracle_independent_of_old_inputs(self):
        block = self.x[:, :6].copy()
        teachers = self.own[None].copy()
        state = State.start(block, teachers)
        block[:] = 0
        teachers[:] = 0
        state = state.advance(self.x[:, 6:8])
        x = self.x[:, :8].reshape(-1, 41).astype(float)
        y = np.eye(3).repeat(8, axis=0)
        for i in range(len(x)):
            if 2 <= i % 8 < 6:
                q = np.clip(self.own @ x[i], 0, None)
                if q.sum():
                    y[i] = (y[i] + q / q.sum()) / 2
        gram = x.T @ x
        w = np.linalg.solve(gram + np.eye(41)*np.trace(gram)/24, x.T @ y)
        np.testing.assert_array_equal(state.heads()[1], unit(np.rint(w.T*10**9).astype('i8')))

    def test_restart_and_corruption(self):
        state = State.start(self.x[:, :6], self.own[None])
        before = state.dump()
        with np.load(BytesIO(before), allow_pickle=False) as data:
            self.assertEqual(sorted(data.files), ['factor', 'meta', 'moments'])
        other = State.load(before)
        np.testing.assert_array_equal(other.heads(), state.heads())
        np.testing.assert_array_equal(State.load(state.dump(single=True)).heads(), state.heads()[:1])
        self.assertFalse(other.moments.flags.writeable)
        with self.assertRaises(ValueError):
            State(state.count, state.energy+1, state.factor, state.moments)
        changed = state.moments.copy()
        changed[0, 1, 0] += .5
        with self.assertRaises(ValueError):
            State(state.count, state.energy, state.factor, changed)
        raw = BytesIO()
        np.savez(raw, teacher=self.own)
        with self.assertRaises(ValueError):
            State.load(raw.getvalue())

    def test_malformed_and_mismatched_updates(self):
        state = State.start(self.x[:, :6], self.own[None])
        for bad in (self.x[:, :3], self.x[:2, :2], self.x[:, :2, :-1], self.x[:, :2]*0,
                    self.x[:, :2].astype(float), self.x[:, :2].astype(int)*1100):
            with self.assertRaises(ValueError):
                state.advance(bad)
        for bad in (self.own[None, :2], self.own[None].astype(float), self.own):
            with self.assertRaises(ValueError):
                State.start(self.x[:, :6], bad)

    def test_isolated_no_future(self):
        state = State.start(self.x[:, :6], self.own[None])
        earlier, sizes = study.detached(state, self.x[:, 6:])
        self.x[:, -2:] = self.x[::-1, -2:].copy()
        later, again = study.detached(state, self.x[:, 6:])
        self.assertEqual(sizes, again)
        np.testing.assert_array_equal(earlier[:-1], later[:-1])
        self.assertFalse(np.array_equal(earlier[-1], later[-1]))


class Live(unittest.TestCase):
    def test_complete_replay_and_reject_head_mutation(self):
        rng = np.random.default_rng(419)
        examples = rng.integers(0, 100, (16, 36, 2048), dtype='i2')
        examples[examples < 98] = 0
        _, local, _, banks = next(study.kl.prepare(examples, 28100))
        exam = rng.integers(0, 100, (8, 10, 2048), dtype='i2')
        ledger = study.study.Ledger()
        with patch.object(study, 'detached', wraps=study.detached) as restart:
            sizes = study.evaluate(ledger, 28100, local, banks, exam)
            restart.assert_called_once()
        self.assertEqual(ledger.cost['hard_verified'], 11)
        self.assertEqual(ledger.cost['soft_verified'], 77)
        self.assertEqual(ledger.cost['cumulative_predictions'], 2560)
        self.assertEqual(ledger.scores['later/all/sparse']['n'], 160)
        self.assertEqual(ledger.scores['fixed12/all/hard']['n'], 80)
        for one, all_students, f, b, n in sizes:
            self.assertEqual(f, n*2048*8)
            self.assertEqual(b, 8*8*2048*8)
            self.assertEqual(all_students - one, 7*8*2048*8)
        bad = np.zeros((11, 8, 8, 2048), dtype=np.int64)
        with patch.object(study, 'detached', return_value=(bad, sizes)):
            with self.assertRaisesRegex(ArithmeticError, 'full JO'):
                study.evaluate(ledger, 28100, local, banks)
            bad[0, 0] = study.kl.teach(local[:, :6])
            with self.assertRaisesRegex(ArithmeticError, 'full soft'):
                study.evaluate(ledger, 28100, local, banks)

    def test_wrong_kl_inventory(self):
        with TemporaryDirectory() as tmp:
            (Path(tmp) / 'kl.json').write_bytes(b'{}')
            with self.assertRaisesRegex(ValueError, 'different KL'):
                study.run(tmp)
