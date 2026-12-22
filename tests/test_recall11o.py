from copy import deepcopy
import unittest

from vibeweights.continuation11n import Pupil
from vibeweights.curriculum11n import items, vocabulary
from vibeweights.development11m import Course
from vibeweights.meaning11m import evidence
from vibeweights.recall11o import recall


class RecallTests(unittest.TestCase):
    def setUp(self):
        facts = {w: evidence('Lager', w, 10, 4, 2, sign, 0)
                 for w, sign in vocabulary(1701).items()}
        ancestor = Course(dict(shared=[[.2, -.3, .7, .1]], heads={'old': [1., 0.]}), 'prior')
        self.pupil = Pupil(ancestor, 'trial', 'active', facts)
        self.rows = items(1701, 0, 'school', 96)
        for row in self.rows[:32]:
            self.pupil.teach(row)
        self.entry = deepcopy(self.pupil)
        for row in self.rows[32:]:
            self.pupil.teach(row)

    def test_scoring_keeps_both_archives_intact(self):
        initial, final = self.entry.save(), self.pupil.save()
        picks, costs = recall(self.pupil, self.entry, self.rows[:32])
        self.assertEqual(self.pupil.save(), final)
        self.assertEqual(self.entry.save(), initial)
        self.assertGreater(costs['recall'], costs['restricted'])
        for j, choice in enumerate(picks['restricted']):
            self.assertIn(choice, [None, picks['entry'][j], picks['current'][j]])

    def test_wrong_rule_or_empty_evidence(self):
        with self.assertRaises(ValueError):
            recall(self.pupil, self.entry, [])
        self.entry.methods[0].rules[0]['cut'] += 1
        with self.assertRaises(ValueError):
            recall(self.pupil, self.entry, self.rows[:32])
