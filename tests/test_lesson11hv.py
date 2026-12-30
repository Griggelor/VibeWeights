"""Contrasts, untouched controls and real FT settlement on reserved development groups."""
from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

from scripts import lesson11hv as lab
from vibeweights import lesson11hv as hv


class Estimates(TestCase):
    def test_explicit_no_purchase_and_delayed_own_lesson(self):
        # Four equally likely outcomes. With one intercept the three target
        # means are (3-1), (4-1)-2 and (7-4)-(6-2) in hit units.
        x = ((100,)+(0,)*11,)*2
        bids = ((2000000, x), (6000000, x))
        trials = [hv.Trial(bids, k, v) for k, v in enumerate((1, 3, 4, 7))]
        models = hv.learn(trials)
        for coeffs in models.values():
            self.assertEqual([row[0] for row in coeffs], [222222, 111111, -111111])
        self.assertEqual(hv.learn([replace(t, reward=t.reward-2) for t in trials]), models)
        for value in (True, -1, 3):
            with self.assertRaises(ValueError):
                hv.Trial(bids[:1], value, 0)
        self.assertEqual(len(list(hv.Trial(bids[:1], 0, 1).residuals(0))), 2)

    def test_source_displaces_same_activity_and_wait_clips_at_zero(self):
        state = lab.gs.State((0,)*4, (0,)*4, ((-10,)*4,), (1, 4, 1, 2))
        options = lab.gs.quotes(state, lab.lab.prior.load())[1:]
        # Supply known GS priors where only the own bid of activity 1 is nonzero.
        options = tuple(replace(p, value=1000000*int(p.kind == 'one' and p.index == 1)) for p in options)
        delay = (40,)+(0,)*11
        displacement = (0,)*4+(80,)+(0,)*7
        model = (delay, (0,)*12, displacement)
        def scores(m, no=False):
            values = hv.corrected(state, options, (50,)*3, m, nowait=no)
            return {(p.kind, p.index): v for p, v in zip(options, values, strict=True)}
        self.assertEqual(scores(model)['import', 1], 10)
        self.assertEqual(scores(model)['import', 0], -10)
        self.assertEqual(scores(model, True)['import', 1], 20)
        self.assertEqual(scores(((-40,)+(0,)*11, *model[1:])), scores(model, True))
        with self.assertRaises(ValueError):
            hv.corrected(state, options[1:], (50,)*3, model)

    def test_rare_and_trimmed_criteria_cannot_be_bypassed(self):
        def result(group_gains, rare):
            groups = []
            for d in group_gains:
                c = {a: dict(right=20, rare=5, paid=0) for a in ('joint', *lab.CONTROLS, 'local', 'withdrawn')}
                c['joint'].update(right=20+d, rare=rare)
                groups.append((0, c, 'test'))
            return lab.summarize(groups)['passed']
        self.assertTrue(result((1, 2, 3), 5))
        self.assertFalse(result((1, 2, 3), 4))
        self.assertFalse(result((-1, 2, 3), 6))

    def test_split_boundaries_and_reset_schedule(self):
        starts = set()
        for split, first, size in (('train', 40816, 64), ('exam', 42352, 24), ('transfer', 42928, 24)):
            for i in range(size):
                root, source, budget = lab.cohort(split, i, False)
                self.assertEqual(root, first+24*i)
                self.assertGreaterEqual(1292+source, 1400)
                self.assertGreaterEqual(1000+budget, 1100)
                starts.update(range(root, root+24))
                worlds = [lab.situation(4*source, t, split)[0] for t in range(6)]
                self.assertEqual(len(set(worlds)), 3 if split == 'transfer' else 2)
        self.assertEqual(starts, set(range(40816, 43504)))


class Classroom(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.copies, cls.head, cls.policy = lab.gg.hosts(), lab.lab.lab.gg2(), lab.lab.prior.load()

    def test_catalog_binding_and_single_use(self):
        student = lab.lab.start(self.copies, 1000, root=47000)
        room = lab.Room(self.copies, 1000, 0, self.head, self.policy, root=47000)
        with self.assertRaises(ValueError):
            room.activities(student, 'matched')
        menu = room.activities(student, 'flex')
        self.assertEqual({p.index for p in menu.options if p.kind == 'one'}, set(range(4)))
        ledger = lab.gy.Budget((menu.quote,), 1, (0,))
        ticket = ledger.grants[0]
        for m, mode in ((menu, False), (replace(menu), True), (menu, 1)):
            with self.assertRaises(ValueError):
                room.buy(m, ledger, ticket, student, 'flex', all_options=mode)
            self.assertEqual(ledger.spent, 0)
        room.buy(menu, ledger, ticket, student, 'flex', all_options=True)
        self.assertEqual(ledger.close(), 1)
        with self.assertRaises(ValueError):
            room.activities(student, 'flex')

    def test_hidden_scores_cannot_affect_training(self):
        args = (self.copies, 47000, 1000, 250, self.head, self.policy)
        original = list(lab.train_one(*args))
        apply = lab.gg.apply
        def hidden(school, role, case, action, exam):
            actual, visible = apply(school, role, case, action, exam)
            return 500-actual, visible
        with patch.object(lab.gg, 'apply', hidden):
            self.assertEqual(list(lab.train_one(*args)), original)

    def test_real_ft_and_assignment_reconciliation(self):
        report = lab.run(development=True)
        self.assertEqual({row[4] for row in report['trials']}, {0, 1, 2, 3})
        self.assertEqual(len(report['trials']), 12)
        for result in report['results'].values():
            totals = result['totals']
            for a in lab.ARMS:
                c = totals[a]
                self.assertEqual(c['early']+c['late'], c['paid'])
                self.assertLessEqual(c['paid'], result['cap'])
                self.assertEqual(c['skipped']+sum(c[f'buy_{j}'] for j in range(4)), 24)
                self.assertLessEqual(c['rare'], 2*5*24)
            for a in ('joint', 'flex'):
                c = totals[a]
                self.assertEqual(c['imports'], c['better']+c['worse']+c['same'])
            self.assertEqual(totals['matched']['paid'], totals['joint']['paid'])
            self.assertEqual(totals['local']['paid'], 0)
        self.assertEqual(report['heads'], 2*24*9+sum(s['totals']['flex']['imports'] for s in report['results'].values()))
