from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

from scripts import partial11gg2 as lab
from vibeweights import partial11gg2 as gg


class Partial(TestCase):
    def test_only_same_already_chosen_cases_can_share_an_assessment(self):
        host = lab.hosts()[1]
        a, b = gg.ACTIONS
        plans = [[a]*8, [b, a, a, b]*2, [a]*8, [b]*8]
        with patch.object(lab, 'apply', wraps=lab.apply) as measured:
            packed = lab.evaluate(host, 14737, 'both', plans)
        self.assertEqual(measured.call_count, 16)
        self.assertEqual(packed, [lab.evaluate(host, 14737, 'both', [p])[0] for p in plans])
        self.assertEqual([x[0] for x in packed], [0, 9, 0, 15])

    def test_visible_count_and_tie_are_distinct(self):
        a, b = gg.ACTIONS
        rows = (('betrieb', a, 0), ('betrieb', b, 5))
        self.assertEqual(gg.hist(rows, 'betrieb'), [[1, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 1]])
        values = gg.scores([0]*12, rows, 'betrieb')
        self.assertEqual((values['vote'], values['threshold'], values['sum']), (0, -1, -5))
        model = gg.fit([(rows, ('betrieb', a, 3))])
        self.assertGreater(gg.score(model, rows, 'betrieb'), 0)
        self.assertEqual(gg.score(model, rows, 'betrieb'), -gg.score(model, (
            ('betrieb', b, 0), ('betrieb', a, 5)), 'betrieb'))
        with self.assertRaises(ValueError):
            gg.fit([(rows, ('betrieb', a, 6))])

    def test_coupled_conditions_and_valid_cases(self):
        cases = [lab.probes(14737, name) for name in lab.WORLDS]
        for old, wide, masked, both in zip(*cases, strict=True):
            self.assertEqual(replace(old, visibility=masked.visibility), masked)
            self.assertEqual(replace(wide, visibility=both.visibility), both)
            self.assertEqual(replace(old, sizes=wide.sizes), wide)
            for mutation in (dict(hot=True), dict(sizes=(2, 2)), dict(truth=[True, False])):
                with self.assertRaises(ValueError):
                    replace(both, **mutation)

    def test_actual_short_run_and_boundaries(self):
        for starts in ((), [14545], [14737, 14737], [14737.0]):
            with self.assertRaises(ValueError):
                lab.run(starts, [14545])
        report = lab.run([14737], [14545])
        self.assertEqual(report['calibration_contacts'], 256)
        self.assertEqual(len(report['rows']), 4)
        for _, name, *steps in report['rows']:
            for prev, current in zip(steps, steps[1:]):
                for a, b in zip(prev, current, strict=True):
                    self.assertEqual(a[1]+b[3]-b[4], b[1])
                    self.assertLessEqual(b[2], b[1])
                    if name in ('old', 'wide'):
                        self.assertEqual(b[2], b[1])
