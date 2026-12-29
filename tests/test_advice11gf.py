"""GF allocation, factual training and one real FG batch."""
from dataclasses import replace
from unittest import TestCase

from scripts import advice11gf as lab
from vibeweights.advice11gf import Card, Model, allocation


class Advice(TestCase):
    def setUp(self):
        self.card = Card((1, -1), False, True, 2, 1, True)

    def test_limit_opportunity_and_ties(self):
        card = self.card
        options = [[(1, 10)], [(2, 6)], [(2, 6)]]
        self.assertEqual(allocation((card,)*3, options, limit=2), (0, 2, 2))
        self.assertEqual(allocation((card,)*3, [[(2, 0)]]*3), (0,)*3)
        self.assertEqual(allocation((card,)*3, options, limit=0), (0,)*3)

    def test_no_purchase_before_whole_plan_validation(self):
        def forbidden(_):
            self.fail('premature teacher call')
        for action in (True, 1, 2, -1):
            with self.assertRaises(ValueError):
                lab.execute((self.card, replace(self.card, own=0, delay=False)),
                            (forbidden, forbidden), (2, action))
        self.assertEqual(lab.execute((self.card,), (forbidden,), (0,)), (0,))

    def test_no_counterfactual_or_partial_calibration(self):
        model = Model()
        row = (self.card, 2, -1, True, 3)
        for event in ((self.card, 0, 1, True, 3), (self.card, 2, False, True, 3),
                      (self.card, 2, -1, True, -2)):
            with self.assertRaises(ValueError):
                model.observe([row, event])
            self.assertFalse(model.counts)
        with self.assertRaises(ValueError):
            model.release(self.card, 0, 1)

    def test_odd_delay_and_missing_vote_paid_in_full(self):
        rows = [(self.card, 2, 1, True, 5), (self.card, 2, 0, True, 5)]
        model = Model()
        result = lab.score(rows, model, 'learned', overrides=[(False, True), (False, False)])
        self.assertEqual(result, [3, 0, 7, 2, 0, 2, 1, 2, 3, 0])
        for flags in ([(False, 1)]*2, [(False, True)], [(True, False, False)]*2):
            with self.assertRaises(ValueError):
                lab.score(rows, model, 'learned', overrides=flags)

    def test_training_partition_and_real_application(self):
        for training, exam in (([1000], [1000]), ([1032], [1032]), ([1000]*2, [1032])):
            with self.assertRaises(ValueError):
                lab.run(training, exam)
        data = lab.run([1000], [1032])
        self.assertEqual([len(x[1]) for x in data['cases']], [len(data['training']), 17])
        for series, ceiling in ((data, 17), (data['exploratory'], 4)):
            for row in series['series'][0].values():
                self.assertEqual(sum(row[:3]), sum(r[1] for r in data['cases'][1][1]))
                self.assertLessEqual(row[3], ceiling)
