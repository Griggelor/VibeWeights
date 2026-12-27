from unittest import TestCase

import numpy as np
import revise11cf as cf
from vibeweights.campus11au import Learner
from vibeweights.revise11cf import answers, apply, replay, revoke


class Revision(TestCase):
    def setUp(self):
        self.base = tuple(Learner(108, 4, 37, hidden=128).w)
        self.ctx, self.events, self.queries, self.material = cf.prepare(27, True, self.base)

    def test_blind_split_and_contrary_premises(self):
        facts, held, seen, anchors, known, fit, basis, log = cf.design(27, True)
        self.assertEqual(int(fit.sum()), 1460)
        np.testing.assert_array_equal(np.bincount(facts[~known]), [1]*4)
        self.assertFalse(fit.reshape(96, 16)[~known].any())
        self.assertFalse((seen == held[:, None]).any())
        for _, obj, target in log:
            self.assertNotIn(obj, anchors)
            self.assertNotIn(target, [facts[obj], held[obj]])
            np.testing.assert_array_equal(fit.reshape(96, 16)[obj], np.arange(16) < 12)
            np.testing.assert_allclose(self.queries[1][16*obj], basis[obj]+basis[100]+basis[104])

    def test_row_algebra_and_explicit_branch(self):
        ctx = self.ctx
        _, obj, value = self.events[0]
        ref = ctx.references[value]
        row, _ = replay(self.base, ctx, 'row', self.events[:1])
        old = ctx.keys @ self.base[0]
        expected = old.copy()
        expected[obj] = old[ref]
        np.testing.assert_allclose(ctx.keys @ row[0], expected, atol=1e-12)
        projected, _ = replay(self.base, ctx, 'direction', self.events[:1])
        diff = ctx.keys @ projected[0] - old
        np.testing.assert_allclose(diff, diff @ ctx.direction @ ctx.direction.T, atol=1e-12)
        self.assertGreater(np.linalg.norm(diff[obj]), .01)
        prior = answers(self.base, {}, *self.queries)
        external = answers(*replay(self.base, ctx, 'table', self.events[:1]), *self.queries)
        same = (self.queries[2] != obj) | self.queries[3]
        np.testing.assert_array_equal(external[same], prior[same])
        np.testing.assert_array_equal(external[~same], prior[16*ref:16*ref+16])

    def test_dependent_veto_before_replay_and_snapshot_corruption(self):
        a, b, c = self.events
        with self.assertRaisesRegex(ValueError, 'dependent'):
            revoke((a, b, c, (4, b[1], 3)), 2, 96)
        for log in [(a, a), (b, a), ((1, -1, 0),), ((1, 0, 4),), ()]:
            with self.assertRaises(ValueError):
                revoke(log, 1, 96)
        self.assertEqual(revoke(self.events, 2, 96), (a, c))
        state = replay(self.base, self.ctx, 'full', (a, c))
        self.assertTrue(all(np.any(w != v) for w, v in zip(state[0], self.base)))
        expected = cf.pack({'full': state}, (a, c))
        for key in ('log', 'full0'):
            broken = {**expected, key: expected[key].copy()}
            broken[key].flat[0] += 1
            with self.assertRaisesRegex(ValueError, 'mismatch'):
                cf.check(broken, expected)

    def test_gross_loss_cannot_be_cancelled_by_gain(self):
        facts, known, y, z, _, sy = self.material
        _, obj, val = self.events[0]
        before = np.r_[y, z, sy]
        after = before.copy()
        peer = np.flatnonzero((facts == facts[obj]) & known & (np.arange(96) != obj))[0]
        before[16*peer] = (before[16*peer]+1) % 4
        after[16*peer+1] = (after[16*peer+1]+1) % 4
        after[16*obj:16*obj+16] = [(val+i//4+i%4) % 4 for i in range(16)]
        after[len(y)+16*obj] = (after[len(y)+16*obj]+1) % 4
        result = cf.score(before, after, self.material, self.events[:1], None)
        self.assertEqual(result['source'], [1, 22*16-1])
        self.assertEqual(result['known'], [12, 12])
        self.assertEqual(result['held'], [4, 4])
        self.assertEqual(result['conflict'], [1, 16])

    def test_exact_limits_and_no_pooling_of_known_and_held(self):
        item = dict(known=[95, 100], held=[19, 20], others=[1, 100], changed=10)
        rows = [dict(seed=s, verified=True, baseline=[1472, 1472],
                     arms={a: dict(item) for a in cf.ARMS}) for s in cf.SEEDS]
        rows[0]['arms']['row']['held'] = [18, 20]
        rows[0]['arms']['full']['others'] = [2, 100]
        totals = cf.summarize(rows)['totals']
        self.assertTrue(totals['direction']['passed'])
        self.assertEqual(totals['row']['failed'], ['held'])
        self.assertEqual(totals['full']['failed'], ['others'])
        with self.assertRaises(ValueError):
            cf.summarize(rows[:-1])

    def test_gradient_against_numerical_cross_entropy(self):
        _, obj, value = self.events[0]
        x = self.queries[1][16*obj]
        ws, _ = apply(self.base, {}, 'full', self.ctx, self.events[0])

        def loss(a, b, w, d):
            logits = np.tanh(x @ a + b) @ w + d
            return np.log(np.exp(logits).sum())-logits[value]

        for block, original in enumerate(self.base):
            offset = np.zeros_like(original)
            offset.flat[np.argmax(abs(ws[block]-original))] = 1e-5
            alternative = list(self.base)
            alternative[block] = original + offset
            plus = loss(*alternative)
            alternative[block] = original - offset
            derivative = (plus-loss(*alternative))/2e-5
            self.assertAlmostEqual(float(((original-ws[block])*offset).sum()/1e-6),
                                   float(derivative), places=7)

    def test_persisted_history_in_fresh_interpreters(self):
        import json
        import os
        from pathlib import Path
        import subprocess
        import sys
        import tempfile

        with tempfile.TemporaryDirectory() as work:
            for mixed in (False, True):
                folder = Path(work) / f'27-{mixed}'
                folder.mkdir()
                np.savez(folder / 'base.npz', *self.base)
            for stage in range(5):
                subprocess.run([sys.executable, '-c',
                                'import revise11cf as cf, sys; cf.SEEDS=(27,); '
                                'cf.resume(cf.Path(sys.argv[1]), int(sys.argv[2]))', work, str(stage)],
                               check=True, timeout=30, env={**os.environ,
                               'PYTHONPATH': os.pathsep.join(map(str, sys.path)),
                               'OPENBLAS_NUM_THREADS': '1', 'OMP_NUM_THREADS': '1'})
            for mixed in (False, True):
                folder = Path(work) / f'27-{mixed}'
                for name, ids in [('A',[1]), ('AB',[1,2]), ('ABC',[1,2,3]), ('AC',[1,3])]:
                    data = json.loads((folder / (name+'.json')).read_text())
                    self.assertTrue(data['verified'])
                    self.assertEqual([e[0] for e in data['revisions']], ids)
                with np.load(folder / 'AC.npz') as data:
                    self.assertEqual(len(data['table']), 2)
                    self.assertNotIn(self.events[1][1], data['table'][:, 0])
