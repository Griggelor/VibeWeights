"""PT11F sender-side acceptance fitting and feedback isolation."""
from copy import deepcopy
from fractions import Fraction
import unittest

from vibeweights import needs11f as needs


def exact_fit(groups):
    """Solve the small ridge problem by rational Gauss-Jordan elimination."""
    rows = []
    for group in groups:
        for point, bit in group:
            x, y, z = map(Fraction, point[:3])
            rows.append([Fraction(1), x, y, z, x**2, y**2, z**2, x*y, z*x, z*y, int(bit)])
    a = [[int(i == j) + sum(row[i]*row[j] for row in rows) for j in range(11)]
         for i in range(10)]
    for i in range(10):
        a[i] = [v / a[i][i] for v in a[i]]
        for j in range(10):
            if j != i:
                a[j] = [v - a[j][i]*b for v, b in zip(a[j], a[i])]
    return [float(row[-1]) for row in a]


class NeedsTests(unittest.TestCase):
    def setUp(self):
        self.pool = [((2*i-31)/32, 0., 0., 1.) for i in range(32)]
        self.groups = [[((k/8, j/256, 0., 1.), k > 0) for k in (-7,-5,-3,-1,1,3,5,7)]
                       for j in range(1,17)]

    def test_exact_coefficients_with_cross_terms_and_intercept_penalty(self):
        groups = [[((k/32, (j-2)/4, ((k*j+3)%9-4)/4, 1.), (k+j)%3 == 1)
                   for k in range(8)] for j in range(5)]
        for weights in (groups, self.groups[:4]):
            for value, reference in zip(needs._fit(weights), exact_fit(weights), strict=True):
                self.assertAlmostEqual(value, reference, places=12)

    def test_cold_start_ties_and_exploration_order(self):
        before = deepcopy((self.pool, self.groups))
        self.assertEqual(needs.propose(self.pool, []), list(range(8)))
        zero = [[(point, False) for point, _ in self.groups[0]]]
        self.assertEqual(needs.propose(self.pool, zero), list(range(8)))
        self.assertEqual(needs.propose(self.pool, self.groups), [0,1,26,27,28,29,30,31])
        self.assertEqual((self.pool, self.groups), before)

    def test_drifts_and_independent_histories(self):
        positive = self.groups[:8]
        negative = [[(point, not bit) for point, bit in group] for group in self.groups[8:]]
        old = needs.propose(self.pool, positive)
        new = needs.propose(self.pool, negative)
        self.assertNotEqual(old, new)
        self.assertEqual(needs.propose(self.pool, positive+negative), new)
        self.assertEqual(needs.propose(self.pool, negative+positive), old)
        self.assertEqual(needs._fit(positive+negative), needs._fit(negative))
        self.assertEqual(needs.propose(self.pool, positive), old)

    def test_rounding_before_tie_break(self):
        close = [(i*1.e-16, 0., 0., 1.) for i in range(32)]
        self.assertEqual(needs.propose(close, self.groups), list(range(8)))

    def test_no_current_menu_or_repeated_points_in_feedback(self):
        point = self.groups[0][0][0]
        for menu in ([point]+self.pool[1:], self.pool[:-1]+[self.pool[0]]):
            with self.assertRaises(ValueError):
                needs.propose(menu, self.groups)
        with self.assertRaises(ValueError):
            needs.propose(self.pool, self.groups + self.groups[:1])

    def test_feedback_is_exactly_one_bit_per_past_offer(self):
        point, bit = self.groups[0][0]
        # Validate even the historical prefix excluded from the fitting window.
        for bad in ((point, int(bit)), (point, .55), (point, bit, 1), (point, None),
                    (point+(0,), bit), ((0.,0.,0.,True), bit), None):
            groups = deepcopy(self.groups)
            groups[0][0] = bad
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                needs.propose(self.pool, groups)
        for bad in (None, [[]], [self.groups[0][:-1]], [self.groups[0]+self.groups[1][:1]]):
            with self.assertRaises(ValueError):
                needs.propose(self.pool, bad)

    def test_invalid_candidate_rejected_before_first_lesson(self):
        for bad in ((0.,0.,float("nan"),1.), (0.,0.,1.1,1.), (True,0.,0.,1.),
                    (1.,1.,1.,0.), (0.,0.,0.,1.,False), [0.,0.,0.,1.]):
            with self.assertRaises(ValueError):
                needs.propose(self.pool[:-1]+[bad], [])
        with self.assertRaises(ValueError):
            needs.propose(self.pool[:-1], [])
