"""Evolving lines, joint assignments and exact observation accounting."""
from dataclasses import replace
from unittest import TestCase

from scripts import roles11gw as g
from vibeweights.roles11gw import Roles, advance
from vibeweights.specialists11gh import Expert


class RoleTest(TestCase):
    def setUp(self):
        self.base = Roles.begin(('x', 'y'), ('A', 'B'))

    def test_exact_discount_and_one_joint_reservation(self):
        # Both prefer A. Sending A to y gives the larger total across both tasks.
        wins = (True, True)
        split = (False, True)
        lost = (False, False)
        result = self.base.update(((wins, split), (wins, lost)))
        self.assertEqual(result.allocation(True), (0, 0))
        self.assertEqual(result.allocation(), (1, 0))
        self.assertEqual(result.trials(True), ((1, 3), (3, 1)))
        self.assertEqual(result.trials(), self.base.trials())
        later = ((wins, split), (lost, lost))
        self.assertEqual(result.update(later).scores, ((18, 9), (6, 0)))
        self.assertEqual(result.update(later, 'current').scores, ((12, 6), (0, 0)))
        self.assertEqual(result.update(later, 'sum').scores, ((24, 12), (12, 0)))
        with self.assertRaises(ValueError):
            result.update(later, concentrated=True)
        for bad in ((1, 1), wins[:1], (True, False, True), list(wins)):
            with self.assertRaises(ValueError):
                result.update(((bad, wins), (split, lost)))
        with self.assertRaises(ValueError):
            replace(result, scores=((True, 1), (2, 1)))

    def test_continuing_line_quarter_and_role_switch(self):
        blank = Expert.build('A', 'origin', {'word': (0, 0)})
        one = advance(blank, (('word', (1, 1), 1),), 0)
        two = advance(one, (('word', (1, -1), -1),), 1)
        three = advance(two, (('word', (1, -1), 1),), 2)
        self.assertEqual(three.weights, (('word', (13, -11)),))
        self.assertEqual(three.origin, blank.origin)
        with self.assertRaises(ValueError):
            advance(two, (('word', (1,), 1),), 2)
        with self.assertRaises(ValueError):
            advance(two, (('unknown', (1, 1), 1),), 2)

    def test_no_examples_repeated_across_periods_or_used_for_prior_training(self):
        data = g.materials(22640)
        seen = set()
        for t in range(3):
            tasks = g.inputs(data, t)
            rare = data[3]
            self.assertEqual(sum(w == rare for w, _ in tasks[24:]), 6)
            self.assertEqual(len(tasks), len(set(tasks)))
            self.assertTrue(seen.isdisjoint(tasks))
            seen.update(tasks)
        hypotheses = {(w, g.gh.pattern(i)) for w, row in data[0].items() for i in row[:357]}
        self.assertTrue(seen.isdisjoint(hypotheses))

    def test_actual_periods_costs_agreement_and_reordering(self):
        result = g.run([22640])
        rows = result['rows']
        self.assertEqual(result['summary'], g.summary(rows[::-1]))
        with self.assertRaises(ValueError):
            g.summary(rows[:-1])
        with self.assertRaises(ValueError):
            g.summary(rows + [rows[0]])
        self.assertEqual(rows[0][3:], rows[3][3:])
        self.assertEqual(rows[0][3:], rows[6][3:])
        self.assertEqual(len(set(rows[-1][4])), 3)
        self.assertTrue(all(a != b for a, b in zip(rows[3][4], rows[4][4])))
        for r in rows:
            self.assertEqual(r[8][1], r[8][2])
            self.assertEqual(r[7][0], 0)
            self.assertGreater(r[7][1], r[7][-1])
            self.assertGreater(r[7][-1], 0)
            self.assertEqual(set(r[6][-1]), set('0123'))
            if not r[2]:
                self.assertEqual(r[5][0], r[5][1])
                self.assertEqual(len(set(r[6][1:])), 1)
