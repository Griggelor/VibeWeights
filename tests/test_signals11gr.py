"""Chronology and counterfactual isolation in the three-signal study."""
from unittest import TestCase

from scripts import signals11gr as lab
from vibeweights.advice11gf import Card, Model
from vibeweights.signals11gr import Tracker, modes

C = Card((1, -1), False, True, 2, 1, True)


class Signals(TestCase):
    def test_only_demand_and_visibility_survive_missing_truth(self):
        tracker = Tracker('r', Model())
        rows = ((C, 1, -1), (C, 1, 1), (C, 2, 0))
        first = tracker.issue(rows)[0]
        self.assertEqual(first.estimates[0][0], (500, 6000, 875))
        second = tracker.issue(rows)[0]
        reports = ((None, 3), None, (True, 4))
        for key, bad in [(second.key, reports), (first.key, (*reports[:2], (1, 4))),
                         (first.key, ((False, 1),)), (first.key, (*reports[:2], (True, -1)))]:
            with self.assertRaises(ValueError):
                tracker.settle(key, bad)
            self.assertFalse(tracker.all)
            self.assertEqual(tracker.pending, (first, second))
        errors = tracker.settle(first.key, reports)
        self.assertEqual(errors, (500**2, 3000**2+2000**2, 875**2+125**2, 1, 2))
        self.assertEqual(tracker.all['cases', True], 2)
        self.assertEqual(tracker.all['usage', True], 7)
        self.assertEqual(tracker.all[C.votes, False, True], 1)
        self.assertEqual(tracker.all['reply', False, 2, True, 0], 1)
        self.assertFalse(any(k[0] == 'reply' and k[2] == 1 for k in tracker.all if type(k) is tuple))
        with self.assertRaises(ValueError):
            tracker.settle(first.key, reports)

    def test_three_independent_losses_and_low_visibility_protection(self):
        models = [Model() for _ in range(3)]
        history = ((4, 1, 7, 3, 5, 1, 0, 2, 9),)
        self.assertEqual(modes('separate', models, history), (2, 0, 1))
        models[1].counts['all'] = 13
        self.assertEqual(modes('separate', models, history), (1, 0, 1))
        self.assertEqual(modes('unguarded', models, history), (2, 0, 1))
        self.assertEqual(modes('joint', models, history), (2, 2, 2))

    def test_delayed_key_binding_and_aging(self):
        tracker = Tracker('r', Model(), 'short')
        same = Tracker('r', Model(), 'short')
        rows = ((C, 0, 0),)
        foreign = same.issue(rows, binding='other')[0]
        first = tracker.issue(rows)[0]
        self.assertNotEqual(first.key, foreign.key)
        with self.assertRaises(ValueError):
            tracker.settle(first.key, ((True, 1),))
        for t in range(5):
            ticket = tracker.pending[0]
            tracker.issue(rows)
            with self.assertRaises(ValueError):
                tracker.view()
            tracker.settle(ticket.key, ((t == 0, 1),))
        model, _ = tracker.view()
        self.assertEqual((model.counts[C.votes, False, True], tracker.all[C.votes, False, True]), (0, 1))
        self.assertEqual(model.counts[C.votes, False, False], 128)
        self.assertEqual(len(tracker.losses), 4)

    def test_paired_worlds_hold_visible_cases_fixed(self):
        c, _, y, reports = lab.batch(1232, 10, 'stable')
        other, _, y2, masked = lab.batch(1232, 10, 'visibility')
        self.assertEqual((c, y), (other, y2))
        self.assertNotEqual(reports, masked)
        other, _, y2, _ = lab.batch(1232, 10, 'demand')
        self.assertEqual(c, other)
        for (t, n), (t2, n2) in zip(y, y2):
            self.assertEqual(t, t2)
            self.assertEqual(abs(n-n2), 6)
        with self.assertRaises(ValueError):
            lab.run([1232, 1232])
