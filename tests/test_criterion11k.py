"""PT11K. A scored candidate cannot teach the criterion before its check."""
from math import log, sqrt
from sys import float_info
from unittest import TestCase

from vibeweights.criterion11k import Criterion


class CriterionTests(TestCase):
    def test_neutral_until_completed_observation_even_if_perfect(self):
        ranker = Criterion()
        self.assertEqual(ranker.predict((.3,)), .3)
        self.assertEqual(ranker.predict((.2, 1, 0)), .2)
        ranker.observe((.1, .2), .1)
        ranker.observe((.2, .5), .2+1.e-13)
        self.assertEqual(ranker.units, ())
        with self.assertRaises(ValueError):
            ranker.predict((.2,))
        ranker.observe((.2, .5), .2-1.e-12)
        self.assertEqual(len(ranker.units), 1)

    def test_ordered_normalized_updates_and_no_duplicate_center(self):
        # A separation of one produces activation 1/2 for the other center.
        ranker = Criterion(width=1/sqrt(2*log(2)))
        x, y = (.75, 0.), (.75, 1.)
        ranker.observe(x, .25)
        snapshot = ranker.units
        self.assertEqual(snapshot, ((x, -.25),))
        self.assertAlmostEqual(ranker.predict(y), .625)
        ranker.observe(y, .125)
        # One shared residual of -.5, normalization 1.25 for both weights.
        self.assertAlmostEqual(ranker.units[0][1], -.35)
        self.assertAlmostEqual(ranker.units[1][1], -.2)
        self.assertAlmostEqual(ranker.predict(x), .3)
        ranker.observe(x, .8)
        self.assertEqual(tuple(c for c, _ in ranker.units), (x, y))
        self.assertAlmostEqual(ranker.units[0][1], -.15)
        self.assertAlmostEqual(ranker.units[1][1], -.1)
        self.assertEqual(snapshot, ((x, -.25),))
        with self.assertRaises(AttributeError):
            ranker.units = ()
        with self.assertRaises(TypeError):
            ranker.units[0][0][0] = 0.

    def test_predictions_are_not_clipped_and_heads_have_private_histories(self):
        a, b = Criterion(width=10, rate=1), Criterion(width=10, rate=1)
        a.observe((0.,), 1.)
        self.assertEqual(b.predict((0.,)), 0.)
        b.observe((1.,), 0.)
        self.assertGreater(a.predict((1.,)), 1.)
        self.assertLess(b.predict((0.,)), 0.)
        old = a.units
        a.observe((0.,), a.predict((0.,)))
        self.assertEqual(old, a.units)

    def test_replay_without_withdrawn_evidence(self):
        history = [((.25, .6), .75), ((.3, .2), .4), ((.25, .6), .1)]

        def replay(rows):
            ranker = Criterion()
            scores = []
            for features, outcome in rows:
                scores.append(ranker.predict(features))
                ranker.observe(features, outcome)
            return scores, ranker.units

        original, units = replay(history)
        self.assertEqual(replay(history), (original, units))
        revised, reduced = replay(history[:1]+history[2:])
        self.assertEqual(original[0], revised[0])
        self.assertNotEqual(original[2], revised[1])
        self.assertEqual(len(reduced), 1)
        self.assertNotEqual(units[0], reduced[0])

    def test_independent_dimensions_and_growth_beyond_lesson_budget(self):
        for dimension in (1, 5, 65):
            ranker = Criterion(width=.0001)
            for i in range(257):
                x = (i/256,)*dimension
                y = 1 if i < 128 else 0
                self.assertEqual(ranker.predict(x), x[0])
                ranker.observe(x, y)
                self.assertAlmostEqual(ranker.predict(x), (y+x[0])/2)
            self.assertEqual(len(ranker.units), 257)

    def test_extreme_parameters_and_atomic_update(self):
        ranker = Criterion(width=5.e-324)
        ranker.observe((0.,), .2)
        self.assertEqual(ranker.predict((1.,)), 1.)
        self.assertEqual(ranker.predict((0.,)), .1)
        ranker = Criterion(rate=float_info.max)
        ranker.observe((0.,), 1)
        before = ranker.units
        with self.assertRaises(ValueError):
            ranker.observe((.01,), 0.)
        self.assertEqual(ranker.units, before)

    def test_invalid_inputs_do_not_change_state(self):
        for x in (None, True, -1, float("inf"), float("nan"), 10**400):
            with self.assertRaises(ValueError):
                Criterion(width=x)
            with self.assertRaises(ValueError):
                Criterion(rate=x)
        with self.assertRaises(ValueError):
            Criterion(width=0)
        ranker = Criterion()
        for x in (None, True, -.01, 1.1, float("inf"), float("nan"), 10**400):
            with self.assertRaises(ValueError):
                ranker.observe((.5,), x)
        ranker.observe((.2, .4), .5)
        before = ranker.units
        for features in (None, [], (), (.2,), [.3, .4], (None, .1), (False, 1),
                         (.5, -.1), (1.01, .5), (.3, float("nan")), (.2, float("inf"))):
            with self.assertRaises(ValueError):
                ranker.observe(features, 0.)
            with self.assertRaises(ValueError):
                ranker.predict(features)
        self.assertEqual(ranker.units, before)
