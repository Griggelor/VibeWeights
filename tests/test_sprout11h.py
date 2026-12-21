"""PT11H private capacity, growth neutrality and ordered gradient checks."""
from copy import deepcopy
from math import exp, log, sqrt
from unittest import TestCase

from vibeweights.sprout11h import fit, grow, probabilities, probability


class SproutTests(TestCase):
    def test_baseline_and_batched_predictions(self):
        x = (1., 1.)
        units = (((0., 0.), 1., 2.), (x, .1, -1.))
        rows = [(x, log(3.)), ((0., 0.), -1.), ((1., 0.), 0.)]
        self.assertAlmostEqual(probability((), x, log(3.)), .75)
        expected = 1 / (1 + exp(-(log(3.) + 2/exp(1) - 1)))
        self.assertAlmostEqual(probability(units, x, log(3.)), expected)
        self.assertEqual(probabilities(units, rows),
                         [probability(units, a, z) for a, z in rows])
        self.assertEqual(probabilities(units, []), [])

    def test_neutral_growth_excludes_used_centers_and_breaks_ties_stably(self):
        units = (((0.,), 1., 0.),)
        batch = [((0.,), 12., 0), ((1.,), 0., 1), ((2.,), 1.e-13, 0)]
        rows = [(x, z) for x, z, _ in batch] + [((.25,), 2.)]
        enlarged = grow(units, batch, .3)
        self.assertEqual(enlarged, units + (((1.,), .3, 0.),))
        self.assertEqual(probabilities(units, rows), probabilities(enlarged, rows))
        self.assertIs(grow(units, batch[:1], 1.), units)
        self.assertIs(grow(units, [], 1.), units)
        trained = (((0.,), 10., 4.),)
        self.assertEqual(grow(trained, batch, .3)[-1][0], (2.,))

    def test_ordered_online_normalized_rule_and_isolation(self):
        width = 1 / sqrt(2*log(2))
        units = (((0.,), width, 0.), ((1.,), width, 0.))
        batch = [((0.,), 0., 1), ((1.,), 0., 0)]
        old = deepcopy((units, batch))
        first = fit(units, batch[:1])
        # Activations 1 and 1/2, normalized by 1.25, all using the same p.
        self.assertAlmostEqual(first[0][-1], .2)
        self.assertAlmostEqual(first[1][-1], .1)
        p = 1 / (1 + exp(-.2))
        both = fit(units, batch)
        self.assertAlmostEqual(both[0][-1], .2 - .2*p)
        self.assertAlmostEqual(both[1][-1], .1 - .4*p)
        self.assertEqual(both, fit(first, batch[1:]))
        self.assertNotEqual(both, fit(units, batch[::-1]))
        self.assertEqual((units, batch), old)
        self.assertEqual(fit((), batch), ())
        self.assertEqual(fit(units, batch, 0), units)
        single = fit(units[:1], batch[1:], rate=.8)
        self.assertAlmostEqual(single[0][-1], -.2)

    def test_no_preschool_width_or_feature_limit(self):
        for dimension in (1, 3, 4, 17):
            units = ()
            for i in range(41):
                x = (float(i),)*dimension
                batch = [(x, 0., 1)]
                enlarged = grow(units, batch, .25)
                self.assertEqual(probability(units, x, 0.), probability(enlarged, x, 0.))
                units = fit(enlarged, batch)
                self.assertGreater(probability(units, x, 0.), .5)
            self.assertEqual(len(units), 41)

    def test_numerical_extremes(self):
        self.assertEqual(probabilities((), [((1.,), -1.e3), ((1.,), 1.e3)]), [0., 1.])
        units = (((0.,), 1.e-300, 1.),)
        self.assertEqual(probability(units, (1.,), 0.), .5)
        self.assertAlmostEqual(probability(units, (0.,), 0.), 1/(1+exp(-1)))
        broad = (((1.e308,), 1.e308, 1.),)
        self.assertAlmostEqual(probability(broad, (-1.e308,), 0.), 1/(1+exp(-exp(-2))))
        with self.assertRaises(ValueError):
            probability((((1.,), 1., 1.e308),)*2, (1.,), 0.)

    def test_bad_units_and_dimensions(self):
        unit = ((0.,), .3, 0.)
        for bad in ([unit], (None,), (unit[:2],), (((), 1., 0.),),
                    (((0., True), .3, 0.),), (((0.,), False, 0.),),
                    (((0.,), .3, float("nan")),), (((0.,), 0., 1.),),
                    (unit, ((1., 0.), .3, 0.))):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                probabilities(bad, [])
        with self.assertRaises(ValueError):
            probabilities((), [((1.,), 0.), ((1., 0.), 0.)])
        with self.assertRaises(ValueError):
            probability((unit,), (0., 1.), 0.)

    def test_reject_invalid_evidence_even_before_growth(self):
        for bad in (None, [None], [([1.], 0., 1)], [((1.,), 0.)],
                    [((1.,), True, 0)], [((1.,), 0., True)], [((1.,), 0., 1.)],
                    [((1.,), 0., 2)], [((1.,), float("inf"), 1)],
                    [((10**1000,), 0., 0)], [((1.,), 0., 0), ((1., 2.), 0., 1)]):
            for operation in (fit, grow):
                with self.subTest(bad=bad, op=operation), self.assertRaises(ValueError):
                    operation((), bad, .5)
        for bad in (None, False, -1., float("inf"), float("nan")):
            for operation in (fit, grow):
                with self.subTest(value=bad, op=operation), self.assertRaises(ValueError):
                    operation((), [], bad)
        with self.assertRaises(ValueError):
            grow((), [], 0.)
