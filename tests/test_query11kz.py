"""Independent budget, lifecycle, operational path and KS linkage checks."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import numpy as np
from scripts import query11kz as lab
from vibeweights.portable11jo import predict
from vibeweights.query11kz import Decision, Forecast, Gate, History, Lease


TIE = Forecast(((-1, .5), (1, .5)))
SAFE = Forecast(((1, 1.),))


class Query(TestCase):
    def test_value_boundary(self):
        # A symmetric one-point surprise reverses the tie with probability 1/2.
        self.assertEqual(TIE.decision(0, 0, 3), (False, True))
        self.assertEqual(TIE.decision(0, 0, 2), (False, False))
        self.assertEqual(TIE.decision(0, 1, 3), (False, False))  # equal to price
        self.assertEqual(TIE.decision(2, 0, 11), (True, False))
        self.assertEqual(SAFE.decision(0, 0, 11), (True, False))
        for masses in ((), ((0, float('nan')),), ((17, 1.),), ((0, .9),)):
            with self.assertRaises(ValueError):
                Forecast(masses)

    def test_learned_geometry_and_price(self):
        rows = [dict(t=t, x=[2+2*t, i, 0, 0, 0, 0, 1],
                     effects=[[0, 0], [0, 0], [1-i, i]])
                for t in range(12) for i in range(2)]
        model = History(rows)
        # Standard deviation .5 gives squared distances 0,4 and odds 5:1.
        forecast = model.forecast(0, rows[0]['x'], 4)
        self.assertAlmostEqual(dict(forecast.masses)[-4], 1/6)
        self.assertAlmostEqual(dict(forecast.masses)[1], 5/6)
        self.assertFalse(model.forecast(0, rows[1]['x'], 1).decision(0, 0, 5)[0])
        with self.assertRaises(ValueError):
            History(rows[:-2])
        with self.assertRaises(ValueError):
            model.forecast(1, rows[0]['x'], 4)

    def test_lag_and_no_new_information(self):
        gate = Gate('learned', 2, 1)
        self.assertEqual(gate.decide(0, 'a', TIE), Decision(False, True))
        with self.assertRaises(ValueError):
            gate.feedback(0, 2, 0)
        for t in (1, 2):
            self.assertFalse(gate.decide(t, 'a', TIE).use)
        with self.assertRaises(ValueError):
            gate.decide(3, 'a', TIE)
        for r, h in ((10, 7), (0, -1), (False, 1)):
            with self.assertRaises(ValueError):
                gate.feedback(0, r, h)
        self.assertTrue(gate.feedback(0, 2, 0))
        with self.assertRaises(ValueError):
            gate.feedback(0, 1, 0)
        self.assertEqual(gate.decide(3, 'a', TIE), Decision(True, False))

    def test_unpaid_or_inconsistent(self):
        g = Gate('frozen', 0, 4)
        with self.assertRaises(ValueError):
            g.decide(0, None, TIE)
        with self.assertRaises(ValueError):
            g.decide(0, 'a', SAFE, sample=True)
        self.assertEqual(g.decide(0, 'a', TIE), Decision(False, False))
        with self.assertRaises(ValueError):
            g.feedback(0, 16, 0)
        with self.assertRaises(ValueError):
            g.close()

    def test_expired_or_recalled_offer_cannot_return(self):
        for recall in (True, False):
            lease = Lease()
            end = 12 if recall else 1
            self.assertEqual(lease.admit(0, 'a', until=end), 'a')
            with self.assertRaises(ValueError):
                lease.admit(1, 'a', until=2)
            self.assertIsNone(lease.admit(1, 'a', until=end, recall=recall))
            self.assertIsNone(lease.admit(2, 'a'))
            self.assertEqual(lease.admit(3, 'b'), 'b')
            self.assertIsNone(lease.admit(4, 'a'))

    def test_revision_and_tail(self):
        g = Gate('full', 2, 1)
        for t in range(12):
            d = g.decide(t, 'a' if t == 0 else 'b', TIE)
            self.assertFalse(d.use)
            if t >= 2:
                self.assertEqual(g.feedback(t-2, 16 if t == 2 else 0, 0), t != 2)
        self.assertEqual(g.close(), 2)
        with self.assertRaises(ValueError):
            g.feedback(10, 16, 0)
        g = Gate('full', 0, 1)
        g.decide(0, 'a', TIE)
        g.feedback(0, 2, 0)
        self.assertFalse(g.decide(1, 'b', TIE).use)
        g.feedback(1, 0, 0)
        with self.assertRaises(ValueError):
            g.decide(2, 'a', TIE)

    def test_doubling(self):
        for delay, expected in ((0, [0, 2, 6]), (2, [0, 3, 7])):
            g = Gate('doubling', delay, 1)
            paid = []
            for t in range(12):
                if g.decide(t, 'a', TIE).check:
                    paid.append(t)
                if t - delay in paid:
                    g.feedback(t - delay, 0, 0)
            self.assertEqual(paid, expected)


def fixture(prior):
    # The local head misses all sixteen cases. Half repairs all.
    x = np.eye(8, dtype=np.int16).repeat(2, axis=0)
    half = np.eye(8, dtype=np.int64)
    heads = {0: np.roll(half, 1, axis=0), 2: half}
    return lab.Frame(x, 'a', [], heads, {(1, 'age'): 0, (1, 'learned'): 2}, {1: prior})


class Live(TestCase):
    def test_exact_budget_and_feedback(self):
        s = lab.Stream('all', 1, 0, 3)
        frames = [fixture(f) for f in (TIE, SAFE, SAFE)]
        with patch.object(lab, 'predict', wraps=lab.predict) as calls:
            results = s.step(0, frames)
            self.assertEqual(calls.call_count, len(lab.ARMS)*3 + len(lab.RANDOM)+1+3+3)
        for arm in (*lab.RANDOM, 'learned'):
            self.assertEqual(sum(r['extra'] for r in s.stats[arm]), 16)
        self.assertTrue(any(s.stats[a][0]['extra'] == 0 for a in lab.RANDOM))
        self.assertEqual(results[0][2], 0)
        self.assertEqual(s.step(1, frames)[0][2], 2)
        self.assertEqual(s.stats['learned'][0]['extra'], 16)

    def test_both_withdrawals_while_weights_still_present(self):
        frames = [fixture(SAFE)]
        for profile in ('expiry', 'recall'):
            s = lab.Stream(profile, 1, 2, 1)
            for t in range(12):
                live = s.step(t, frames)
                if t >= 6:
                    self.assertTrue(all(m == 0 and y is None for _, _, m, _, _, y in live))
                s.tally(live, [lab.audit(frames[0], None)])
            s.close()
            full = s.stats['full'][0]
            self.assertEqual((full['credited'], full['stale']), (4, 2))
            self.assertEqual((full['correct'], full['extra'], full['observed']), (96, 96, 288))
            self.assertEqual((full['net64'], full['blocked']), (6048, 96))

    def test_equal_hit_mutation_detected_in_paid_comparison(self):
        f = fixture(TIE)
        f.heads[2] = np.roll(f.heads[2], 2, axis=0)
        s = lab.Stream('all', 1, 0, 1)
        live = s.step(0, [f])
        a, i, first, ans, second, extra = live[0]
        changed = np.roll(extra, 2)
        self.assertEqual(int((extra == lab.GOLD).sum()), int((changed == lab.GOLD).sum()))
        self.assertFalse(np.array_equal(extra, changed))
        live[0] = (a, i, first, ans, second, changed)
        with self.assertRaisesRegex(ArithmeticError, 'incorrect live'):
            s.tally(live, [lab.audit(f, None)])

    def test_ks_linkage_and_unseen_lessons(self):
        raw = lab.KR.read_bytes()
        policies = lab.ks.policies(raw)
        history = History(json.loads(raw)['rows'])
        model = lab.ks.kl.kd.load(lab.ks.kl.kd.ARCHIVE / 'kd_fit.json')
        rng = np.random.default_rng(411)
        x = rng.integers(0, 100, (8, 36, 2048), dtype='i2')
        other = rng.integers(0, 100, (8, 10, 2048), dtype='i2')
        ref = next(lab.ks.school(28300, x, other, model, policies))
        original = x[:, 12:14].reshape(-1, 2048).copy()
        x[:, 12:] = 0
        source = lab.banks(28300, x, other)['all']
        self.assertEqual(lab.identity(source[1][::-1]), source[0])
        state = lab.ks.kl.jy.Local.fit(x[:, 10:12])
        frame = lab.prepare(0, state, x[:, 12:14].reshape(-1, 2048),
                            source, policies, history, model)
        self.assertEqual(frame.context, ref['x'])
        # Restore the original questions for the after-the-fact audit.
        frame.batch = original
        lab.audit(frame, ref)
        ref['heads'][0] = 'changed'
        with self.assertRaisesRegex(ArithmeticError, 'bound KS'):
            lab.audit(frame, ref)

    def test_all_profiles_with_live_calls(self):
        raw = lab.KR.read_bytes()
        rng = np.random.default_rng(441)
        native = rng.integers(0, 100, (1, 8, 36, 2048), dtype='i2')
        other = rng.integers(0, 100, (1, 8, 10, 2048), dtype='i2')
        model = lab.ks.kl.kd.load(lab.ks.kl.kd.ARCHIVE / 'kd_fit.json')
        charges = []
        def counted(batch, head):
            charges.append(len(batch))
            return predict(batch, head)
        with patch.object(lab, 'predict', counted):
            result = lab.experiment(native, other, lab.ks.policies(raw),
                                    History(json.loads(raw)['rows']), model, None)
        self.assertEqual(result['observed_predictions'], sum(charges))
        self.assertGreaterEqual(result['audit_predictions'], 12 * 3 * 2 * 16)
        self.assertEqual(len(result['comparisons']), 4)
        for group in result['comparisons']:
            learned = group['primary']['learned']['totals']
            self.assertEqual(learned['n'], 5 * 12 * 16)
            self.assertEqual(learned['observed'], learned['n'] + learned['extra'])
            self.assertEqual(learned['extra'] * 16, group['primary']['random']['totals']['extra'])
            for mode in ('expiry', 'recall'):
                self.assertEqual(group['learned_by_profile'][mode]['blocked'], 96)
        self.assertNotIn('heads', json.dumps(result))

    def test_cli_writes_only_result_and_preserves_existing(self):
        with TemporaryDirectory() as d:
            target = Path(d) / 'summary.json'
            args = ['query11kz.py', d, '--output', str(target)]
            with patch('sys.argv', args), patch.object(lab, 'run', return_value={'n': 11}) as run:
                lab.main()
                self.assertEqual(json.loads(target.read_bytes()), {'n': 11})
                with patch('sys.stderr'), self.assertRaises(SystemExit):
                    lab.main()
                run.assert_called_once_with(Path(d))
