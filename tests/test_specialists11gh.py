"""GH input boundaries, revisions, prices, and one isolated end-to-end start."""
from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

from scripts import specialists11gh as study
from vibeweights.specialists11gh import Expert, Team, pin, reliability


class SpecialistTests(TestCase):
    def setUp(self):
        self.home = Expert.build('local', 'own', {'a': (0, 0), 'b': (1,)})
        self.expert = Expert.build('A', 'teacher', {'a': (2, -3)})
        self.team = Team.build('site', [self.expert], self.home)

    def test_exact_signed_learning_and_transfer(self):
        rows = (('a', (2, 1), -3), ('a', (1, 0), 2), ('b', (1,), 1))
        expected = Expert.build('local', 'own', {'a': (-4, -3), 'b': (2,)})
        self.assertEqual(self.team.learn(rows).local, expected)
        self.assertEqual(self.team.learn(rows[:1]).learn(rows[1:]).local, expected)
        self.assertEqual(expected.solve((('a', (0, 1)), ('b', (1,)))), (1, 0))
        self.assertEqual(reliability((-4, -3), (2, -3)), 3077)
        self.assertEqual(reliability((4, 3), (2, -3)), 0)

    def test_no_aliases_or_ambiguous_feature_space(self):
        for bad in ([2, 1], (True, 1), (), ('x',), (1.0,)):
            with self.assertRaises(ValueError):
                Expert.build('member', 'origin', {'a': bad})
        with self.assertRaises(ValueError):
            Team.build('site', [self.expert]*2, self.home)
        with self.assertRaises(ValueError):
            self.team.learn((('b', (1,), False),))
        with self.assertRaises(ValueError):
            self.team.solve((('a', (1,)),))
        with self.assertRaises(ValueError):
            self.team.learn((('unknown', (1,), 1),))
        with self.assertRaises(ValueError):
            self.team.solve(())

    def test_erased_value_cannot_reappear_under_the_same_revision(self):
        cut = self.team.remove_weight('A', 'a', 1)
        self.assertEqual(cut.experts[0].weights, (('a', (2, 0)),))
        with self.assertRaises(ValueError):
            replace(cut, experts=self.team.experts)
        with self.assertRaises(ValueError):
            cut.remove_weight('A', 'a', 1)
        with self.assertRaises(ValueError):
            cut.remove_weight('A', 'a', True)
        with self.assertRaises(ValueError):
            Team.restore(self.team.pack(), pin(cut.pack()))
        with self.assertRaises(ValueError):
            replace(cut.remove_source('A'), experts=self.team.experts)

    def test_disjoint_exam_and_correct_materialized_charges(self):
        counts = []
        paid = study.paid

        def observe(*args):
            records = paid(*args)
            counts.append(records)
            return records

        with patch.object(study, 'paid', observe):
            report = study.run([20000])
        self.assertEqual([len(x) for x in counts], ([128]*6+[24, 24])*2)
        held = set(study.exam(study.inputs(20000)))
        self.assertEqual(len(held), 96)
        self.assertFalse(held & {(w, x) for block in counts for w, x, _ in block})
        self.assertEqual(len(report['rows']), 2)
        self.assertEqual(counts[8], counts[12])
        self.assertEqual(counts[8], counts[13])
        self.assertNotEqual(counts[0], counts[4])
        self.assertEqual(report['rows'][0][3][-1], report['rows'][0][3][-2])
        for record in report['rows']:
            masks = [int(x, 16) for x in record[3]]
            self.assertEqual(masks[-1].bit_count()-masks[0].bit_count(), record[4]-record[5])

    def test_numeric_equality_cannot_hide_a_changed_worker_type(self):
        real = study.restart
        for wrong in (bool, float):
            def injected(*args):
                answers, digest = real(*args)
                answers[0][0][0] = wrong(answers[0][0][0])
                return answers, digest
            with self.subTest(wrong=wrong), patch.object(study, 'restart', injected):
                with self.assertRaises(ArithmeticError):
                    study.run([20000])
