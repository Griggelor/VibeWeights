"""Numerical, allocation, hidden-outcome and end-to-end FT checks."""
from unittest import TestCase
from unittest.mock import patch

from scripts import displace11ia as lab
from vibeweights import displace11ia as ia

ZERO = (0,)*12
POSITIVE = (10**6,)+(0,)*11
RATES = tuple(ia.gy.Rates(str(i), ((1, v), (2, 0))) for i, v in enumerate((700000, 900000, 400000, 500000)))


class Price(TestCase):
    def test_paired_contrast_and_ridge(self):
        x = (100,)+(0,)*11
        expected = (117647,)+(0,)*11
        self.assertEqual(ia.learn(((x, 11, 12), (x, 100, 103))), expected)
        self.assertEqual(ia.learn(((x, 19, 20), (x, 9, 12))), expected)
        self.assertEqual(ia.predict(x, expected), 117647)
        for sample in ((x, 1, True), (x, -1, 0), (x, 0, 321), (x[1:], 0, 0)):
            with self.assertRaises(ValueError):
                ia.learn((sample,))

    def test_marginal_value_and_shifted_price(self):
        x = ia.features(RATES, 2)
        self.assertEqual(x, (100, -50, 0, 50, 25, 0, 40, 70, 90, 0, 63, 0))
        self.assertEqual(ia.features(RATES[::-1], 2), x)
        self.assertEqual(ia.choose(RATES, 2, 0, ZERO), (0, 0, -1, -1))
        self.assertEqual(ia.choose(RATES, 2, 0, POSITIVE), (-1, 0, -1, -1))
        self.assertEqual(ia.choose(RATES, 2, 1, POSITIVE), (0, 0, -1, -1))
        self.assertEqual(ia.choose(RATES, 0, 5, ZERO), (-1,)*4)
        for args in ((RATES, 0, 0, ZERO), (RATES, True, 2, ZERO),
                     (RATES, 5, True, POSITIVE), (RATES, 5, 2, ZERO[1:]),
                     (RATES[:3]+RATES[:1], 1, 1, ZERO)):
            with self.assertRaises(ValueError):
                ia.choose(*args)

    def test_rare_veto_applies_to_the_displaced_lesson_only(self):
        def choose(topic):
            state = lab.hb.gs.State((0,)*4, (0,)*4, (), (1, 4, 2, 1))
            options = (lab.hb.gs.Plan('one', topic, lab.hb.gg.ACTIONS[0], 1, 0),
                       lab.hb.gs.Plan('teach', topic, lab.hb.gg.ACTIONS[0], 2, 0))
            menus = tuple(lab.hb.hb.Menu(state, options, q, 'test') for q in RATES)
            return ia.protect(menus, 2, 0, POSITIVE)
        self.assertEqual(choose(0), ((0, 0, -1, -1), True))
        self.assertEqual(choose(1), ((-1, 0, -1, -1), False))

    def test_no_win_from_ties_or_two_large_groups(self):
        def result(gains, sparse, paid=1):
            groups = []
            for d in gains:
                scores = {a: dict(right=20, rare=5, paid=1) for a in lab.ARMS+lab.VIEWS}
                scores['id'].update(right=20+d, rare=sparse, paid=paid)
                groups.append([(4, scores)])
            return lab.summary(groups)['passed']['id']
        self.assertTrue(result((1, 2, 3), 5))
        self.assertFalse(result((0, 0, 0), 5))
        self.assertFalse(result((0, 2, 3), 5))
        self.assertFalse(result((1, 2, 3), 4))
        self.assertFalse(result((1, 2, 3), 6, 2))

    def test_split_boundaries(self):
        starts, sources, budgets = set(), set(), set()
        for split, (_, n) in lab.SPLITS.items():
            for i in range(n):
                root, source, budget = lab.cohort(split, i, False)
                starts.update(range(root, root+24))
                sources.add(1292+source)
                budgets.add(1000+budget)
                options = {lab.cap(split, budget, t) for t in range(6)}
                self.assertEqual(options, {'switch': {2, 6}, 'scarce': {2, 3}}.get(split, {4, 8}))
        self.assertEqual(starts, set(range(43504, 46480)))
        self.assertEqual(sources, set(range(1912, 2036)))
        self.assertEqual(budgets, set(range(1612, 1736)))


class Execution(TestCase):
    def test_both_paid_branches_ignore_hidden_answers(self):
        course = lab.Course()
        trace, _, samples = course.group('train', 0, True, None)
        original = lab.hb.gg.apply

        def changed(*args):
            actual, visible = original(*args)
            return 500-actual, visible

        with patch.object(lab.hb.gg, 'apply', changed):
            other, _, new = course.group('train', 0, True, None)
        self.assertNotEqual(trace, other)
        self.assertEqual(new, samples)
        self.assertEqual(len(samples), 3)
        self.assertEqual(len(course.jobs), 96)

    def test_full_path_and_controls(self):
        report = lab.run(development=True)
        self.assertEqual(report['heads'], (4+3*11)*24)
        self.assertEqual(set(report['passed']), {'ia', 'id', 'ih', 'il'})
        for split in ('exam', 'scarce', 'switch'):
            totals = report['results'][split]['totals']
            for arm in lab.TEST:
                for view in ('_mean', '_withdrawn', '_own'):
                    self.assertEqual(totals[arm]['paid'], totals[arm+view]['paid'])
                self.assertLessEqual(totals[arm]['rare'], 24*10)
                self.assertEqual(totals[arm]['paid'], totals[arm]['early']+totals[arm]['late'])
