"""IW controls, evidence mutations and whole FT adaptation after SQLite restart."""
import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from scripts import scarce11iw as lab
from vibeweights import scarce11iw as iw

VERIFY = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                            'docs/evidence/pt11/source11is/verify_iw.py'))
RATES = tuple(lab.gy.Rates(str(i), ((1, v), (2, 0))) for i, v in enumerate((700000, 900000, 400000, 500000)))
X = lab.ia.features(RATES, 2)


class Selection(TestCase):
    def test_skip_only_no_change_not_zero_gain(self):
        null = lab.ia.features(RATES, 6)
        self.assertEqual(iw.displaced(((null, 8, 8), (X, 9, 9))), ((X, 9, 9),))
        for bad in ((null, 8, 9), (X, True, 2), (X, 0, 321), (X[:4]+(1,)+X[5:], 1, 1)):
            with self.assertRaises(ValueError):
                iw.displaced((bad,))

    def test_changed_mind_and_early_commitment(self):
        a = iw.Auction(4, ((X, 10, 11), (X, 20, 17)))
        self.assertEqual(a.order(RATES, 2, probe=False)[0], (0, 0, -1, -1))
        self.assertEqual(a.order(RATES, 2, probe=True)[0], (-1, 0, -1, -1))
        self.assertTrue(a.decision.changed)
        self.assertLess(a.decision.predicted, 0)
        self.assertGreater(a.decision.frozen, 0)
        self.assertEqual(a.decision.branch, 0)
        with self.assertRaises(ValueError):
            a.order(RATES, 2, probe=False)
        with self.assertRaises(ValueError):
            a.order(RATES, 3, probe=True)
        with self.assertRaises(ValueError):
            iw.Auction(0, ((X, 12, 9),))

    def test_late_flex_and_tie(self):
        a = iw.Auction(2, ((X, 1, 1),))
        a.order(RATES, 2, probe=False)
        self.assertEqual(a.decision.branch, 0)
        late = iw.Auction(3, ((X, 1, 9),))
        self.assertEqual(late.order(RATES, 0, probe=True), ((-1,)*4,)*2)
        self.assertIsNone(late.decision)

    def test_strict_calibration_and_empty_slice(self):
        train = ((X, 11, 12),)
        model = lab.ia.learn(train)
        self.assertFalse(lab.calibrate(train, (), model, model)['passed'])
        tied = lab.calibrate(train, train, model, model)
        self.assertFalse(tied['passed'])
        self.assertEqual(tied['by_cap']['3'], dict(n=0, sse={}))

    def test_coverage_and_no_overlap(self):
        def seeds(groups):
            return {root+t for g in groups for _, root in lab.roster(g) for t in range(6)}
        self.assertEqual(seeds(range(136)), set(range(62000, 65264)))
        self.assertFalse(seeds(range(136)) & seeds(range(200, 240)))
        for g in range(136):
            self.assertEqual([lab.cap(g, t) for t in (0, 2, 4)], VERIFY['caps'](g))
            self.assertEqual(lab.roster(g), tuple((n, r) for n, r, _ in VERIFY['intro'](g)))
        for bad in (True, -1, 136, 199, 240):
            with self.assertRaises(ValueError):
                lab.roster(bad)


class Classroom(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.course = lab.Online(206)
        cls.intro, cls.rows, cls.final, cls.flex = cls.course.uninterrupted()

    def test_fresh_reconstruction_and_unseen_feedback(self):
        g = VERIFY['online'](206)
        self.assertEqual([json.loads(r) for r in self.rows], g['rows'])
        self.assertEqual(self.flex, g['flex'])
        self.assertEqual(self.final.t, 6)
        self.assertEqual(len(self.final.samples), 3)
        self.assertEqual(lab.online_results([g]), VERIFY['online_scores']([g]))
        with patch.object(lab.hb, 'Room', side_effect=AssertionError('reopened')):
            self.assertEqual(self.course.restore(self.intro, self.rows), self.final)

    def test_mutated_history_refused_before_any_new_lesson(self):
        def bad(row):
            yield dict(row, model=[0]*12)
            yield dict(row, choice=dict(row['choice'], predicted=500))
            yield dict(row, arms=row['arms'][::-1])
            row['arms'][0]['left'] += 1
            yield row

        with patch.object(lab.hb, 'Room', side_effect=AssertionError('reopened')):
            for row in bad(json.loads(self.rows[1])):
                with self.assertRaises(ValueError):
                    self.course.restore(self.intro, (self.rows[0], lab.encode(row)))

    def test_confirmed_early_and_late_periods_not_recharged(self):
        with TemporaryDirectory() as d:
            path = Path(d)/'iw.db'
            c = self.course
            lab.journal.create(path, c.contract(), self.intro)
            for t in range(2):
                self.assertEqual(c.advance(path, t), self.rows[t])
                with patch.object(lab.hb, 'Room', side_effect=AssertionError('paid twice')):
                    with self.assertRaises(lab.journal.StalePeriod):
                        c.advance(path, t)
            other = lab.Online(207)
            with self.assertRaises(ValueError):
                other.advance(path, 2)

    def test_independent_comparison_and_edited_hits(self):
        c = lab.Course()
        for g, model in ((200, None), (204, (0,)*12)):
            trace, windows, examples = c.trial(g, model)
            samples = []
            scores = VERIFY['replay'](g, trace, model, [], samples, {})
            self.assertEqual(scores, lab.lab.totals(windows))
            self.assertEqual(lab.encode(samples), lab.encode(examples))
            for col in (1, 3):
                trace[0][0][0][col] += 1
                with self.assertRaises(ValueError):
                    VERIFY['replay'](g, trace, model, [], [], {})
                trace[0][0][0][col] -= 1

    def test_no_hidden_training_signal(self):
        c = lab.Course()
        trace, _, samples = c.trial(201)
        apply = lab.hb.gg.apply
        def altered(*args):
            right, visible = apply(*args)
            return 5-right, visible
        with patch.object(lab.hb.gg, 'apply', altered):
            changed, _, after = c.trial(201)
        self.assertNotEqual(trace, changed)
        self.assertEqual(samples, after)

    def test_equal_budget_control_reconstructed_from_starts(self):
        actual, samples = lab.extra_group(207)
        self.assertEqual(lab.encode(actual), lab.encode(VERIFY['extra_group'](207)))
        self.assertTrue(samples)
        for t in (0, 2, 4):
            self.assertEqual(actual['double'][t]['opening'], 2*actual['flex'][t]['opening'])
