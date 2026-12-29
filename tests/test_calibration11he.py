"""Measured coverage, including an observed zero, and paired held-out paths."""
from unittest import TestCase

from scripts import calibration11he as study
from vibeweights.calibration11he import basis
from vibeweights.frames11ha import Coordinates
from vibeweights.probe11gp import Move, Workshop
from vibeweights.specialists11gh import Expert


class CalibrationTest(TestCase):
    def setUp(self):
        own = Expert.build('here', 'local', {'x': (1, 1, 1)})
        state = Workshop.start('site', own, {'x': 1}, (('A', 'x'), ('B', 'x')), 'uniform')
        for s, row in (('A', (1, 0, 0)), ('B', (1, 1, 0))):
            state = study.gp.apply(state, Move('import', 'x', s), study.Head.build({'x': row}).pack())
        self.state = state
        self.maps = {'A': Coordinates((1, 0, 0)), 'B': Coordinates((1, 2, 0))}

    def test_mask_is_not_inferred_from_nonzero_weight(self):
        with_zero = dict(self.maps, A=Coordinates((1, 2, 0)))
        a = basis(self.state, self.maps, True)['x']
        b = basis(self.state, with_zero, True)['x']
        self.assertEqual([row[:3] for row in a], [(0, 0, 333), (0, 333, 0), (333, 0, 0)])
        self.assertEqual([row[:3] for row in b], [(0, 0, 333), (0, 0, 333), (333, 0, 0)])
        self.assertEqual(a[1][3:5], (500, 0))
        self.assertEqual(b[1][3:5], (0, 500))
        self.assertEqual(basis(self.state, self.maps, False), basis(self.state, with_zero, False))
        self.assertEqual(basis(self.state, dict(reversed(self.maps.items())), True)['x'], a)

    def test_missing_purchase_inconsistent_mask_wrong_dimension(self):
        for maps in ({}, dict(self.maps, A=Coordinates((0, 2, 0))), dict(self.maps, B=Coordinates((1, 2)))):
            with self.assertRaises(ValueError):
                basis(self.state, maps, True)
        with self.assertRaises(ValueError):
            basis(self.state.withdraw('B', 'x'), self.maps, False)

    def test_actual_fit_same_cost_and_unseen_cases(self):
        result = study.run([29001, 29002], [29110, 29111])
        self.assertEqual(len(result['rows']), 4)
        self.assertNotEqual(*result['weights'])
        self.assertEqual(result['rows'][0][3][:1], result['rows'][1][3][:1])
        for _, _, (questions, imports, lessons, size), masks in result['rows']:
            self.assertEqual(imports, 8)
            self.assertIn(questions, (13, 14, 15))
            self.assertEqual(questions+imports+lessons, 28)
            self.assertGreater(size, 0)
            self.assertEqual(len(masks), 12)
        with self.assertRaises(ValueError):
            study.run([29110], [29110])
