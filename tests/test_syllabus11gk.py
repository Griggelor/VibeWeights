from unittest import TestCase
from unittest.mock import patch

from scripts import syllabus11gk as lab
from vibeweights import syllabus11gk as gk


class Syllabus(TestCase):
    def test_cells_and_choice_including_no_support(self):
        for n, offset in ((0, 0), (1, 4), (2, 8), (3, 8), (4, 12), (9, 12)):
            for x, j in ((0, 0), (249999, 0), (250000, 1), (-749999, 2), (-750000, 3)):
                self.assertEqual(gk.cell(n, x), offset+j)
        demand = 1, 1, 2, 4
        policy = [1]*16
        head = [0]*12
        self.assertEqual(gk.choose(policy, head, (), demand), 'einsatz')
        self.assertEqual(gk.choose(policy, head, (), demand, 'blind'), 'wartung')
        for bad in ((1, 2, False, 4), (1, 0, 3, 4), [1, 2, 3, 4]):
            with self.assertRaises(ValueError):
                gk.choose(policy, head, (), bad)

    def test_every_lesson_has_a_paid_outcome_and_receives_no_unbought_feedback(self):
        study = lab.gg.paid
        calls = []

        def observe(host, seed, world, word, visit, slot):
            lesson = study(host, seed, world, word, visit, slot)
            calls.append((seed, world, word, visit, slot, lesson))
            return lesson

        with patch.object(lab.gg, 'paid', observe):
            report = lab.run([15057], [14865])
        self.assertEqual(len(calls), 2*32+2*(6+2*6*8))
        for _, name, gap, demand, paths, baseline, outputs in report['rows']:
            self.assertEqual(paths[0][:4], 4*str(gap))
            self.assertEqual(sorted(demand), [1, 1, 2, 4] if name.endswith('skew') else [2]*4)
            self.assertEqual(sorted(paths[1].count(str(i))+(0 if i == gap else 2) for i in range(4)),
                             [3, 3, 4, 4])
            if name.endswith('flat'):
                self.assertEqual(paths[-1], paths[-2])
            for _, right, visible, missing, gained, dropped in outputs:
                self.assertEqual(right-gained+dropped, baseline[1])
                self.assertLessEqual(max(missing, visible), right)
        facts = {}
        for seed, world, word, visit, _, lesson in calls:
            self.assertEqual(facts.setdefault((seed, world, word, visit), lesson), lesson)

    def test_no_training_leakage_or_unrelated_intervention(self):
        with self.assertRaises(ValueError):
            lab.run([14865], [15057])
        with self.assertRaises(ValueError):
            gk.fit([0]*12, [((('einsatz', 'geprueft', 5),), ('wartung', 'geprueft', 1))])
