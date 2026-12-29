from dataclasses import replace
import unittest

from scripts.confidence11fa2 import independent
from vibeweights.assess11fa import Case, Head, plan
from vibeweights.confidence11fa2 import Projected, conserve, uncertainty


C = Case('port', 'calm', 'a', 'b', 1, 1, 'pending', 0, False, 0., 0.)


def fixed(keep, check, teach):
    return Head(tuple((float(x),)+(0.,)*11 for x in (keep, check, teach)), (1, 1, 1))


class ConfidenceTests(unittest.TestCase):
    def test_move_budget_to_informative_question(self):
        echo = replace(C, world='school', same_origin=True, uses=9)
        withdrawn = replace(C, world='docks', uses=12, status='withdrawn')
        cases = (C, echo, withdrawn)
        h = fixed(-1, .9, -.1)
        self.assertEqual(plan(h, cases, 1), ('hold', 'check', 'keep'))
        self.assertEqual(plan(Projected(h), cases, 1), ('check', 'hold', 'keep'))
        self.assertEqual(conserve(h, cases, 1), ('hold', 'hold', 'keep'))
        self.assertEqual(independent(cases, 1), ('check', 'hold', 'keep'))
        self.assertEqual(independent(cases, 0), ('hold', 'hold', 'keep'))
        self.assertEqual(independent(cases[::-1], 2), ('keep', 'hold', 'check'))

    def test_echo_does_not_forbid_teacher_or_preserving(self):
        case = replace(C, same_origin=True)
        for h, choice in ((fixed(.3, 1, .1), 'keep'), (fixed(.3, 1, .8), 'teach')):
            self.assertEqual(plan(Projected(h), (case,), 2), (choice,))

    def test_uncertainty_can_change_choice(self):
        self.assertAlmostEqual(uncertainty([0., .5, 1.]), (1/3)**.5)
        h = fixed(.3, .5, 0)
        stable = Projected(h, (h, h))
        changed = Projected(h, (fixed(.3, 0, 0), fixed(.3, 1, 0)))
        self.assertEqual(plan(stable, (C,), 1), ('check',))
        self.assertEqual(plan(changed, (C,), 1), ('keep',))
        self.assertEqual(changed.estimate(C)['hold'], 0)
        with self.assertRaises(ValueError):
            Projected(h, (h,))

    def test_omit_whole_start(self):
        groups = [tuple((C, a, r) for a in ('keep', 'teach', 'check')) for r in (-4, 1, 0)]
        p = Projected.from_groups(groups)
        self.assertEqual(p.head.samples, (3, 3, 3))
        self.assertEqual(p.omissions[1], Head.fit(groups[0]+groups[2]))
        self.assertEqual(p.estimate(C), Projected.from_groups(groups[::-1]).estimate(C))
        with self.assertRaises(ValueError):
            Projected.from_groups(groups+[()])

    def test_decisions_survive_the_real_fa_consumer(self):
        from scripts import confidence11fa2 as study
        from vibeweights.experts11el import Council
        self.assertTrue(set(study.SEEDS).isdisjoint(study.fa.SEEDS))
        self.assertTrue(set(study.SEEDS).isdisjoint(study.fa.CALIBRATION))
        seed, group, _, parent, profile, sheet, frozen = next(study.freeze(Projected(fixed(-1, .9, .1))))
        rows = study.fa.exam(seed, profile)
        self.assertEqual(set(frozen), set(study.ARMS))
        for name, (raw, arm) in frozen.items():
            model = Council.unpack(raw, arm['model'])
            scores = study.fa.assess(parent, model, seed, profile, sheet, arm, rows, None)
            self.assertLessEqual(scores['spent'], 6)
            self.assertEqual(scores['right'] + scores['open'] + scores['wrong'], 640)
            if name in ('independent', 'projected', 'cautious', 'conserve'):
                self.assertEqual(scores['linked'], 0)
