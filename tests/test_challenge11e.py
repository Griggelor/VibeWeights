"""PT11E calibration, angular challenge design and evidence withdrawal."""
from copy import deepcopy
import json
import math
import unittest

from vibeweights.challenge11e import choose, confirm, propose


class ChallengeTests(unittest.TestCase):
    def setUp(self):
        self.agree = [(0, 0), (1, 1)]*4
        self.invert = [(1, 0), (0, 1)]*4
        self.mixed = [(0, 1), (0, 0), (1, 0), (1, 1)]*2
        self.groups = [self.agree, self.mixed, self.mixed]

    def test_only_unique_nonconstant_relations(self):
        groups = [self.mixed, self.mixed, [(0, 0)]*8]
        self.assertIsNone(propose(groups))
        groups[1] = self.invert
        original = deepcopy(groups)
        self.assertEqual(propose(groups), (1, True))
        self.assertEqual(propose(json.loads(json.dumps(groups))), (1, True))
        self.assertEqual(groups, original)
        groups[2] = self.agree
        self.assertIsNone(propose(groups))
        groups[1] = [(0, 1)]*8
        self.assertEqual(propose(groups), (2, False))
        groups[2] = [(0, 1), (1, 1)]*4
        self.assertIsNone(propose(groups))

    def test_retraction_also_blocks_apparent_uniqueness(self):
        self.assertEqual(propose(self.groups), (0, False))
        for axis in range(3):
            for pair in ((None, 0), (1, None), (None, None)):
                groups = deepcopy(self.groups)
                groups[axis][2] = pair
                self.assertIsNone(propose(groups))
        self.assertEqual(propose(self.groups), (0, False))

    def test_all_confirmation_pairs_are_required(self):
        for inverse, pairs in ((True, self.invert), (False, self.agree)):
            for n in (8, 16):
                answers = pairs*(n//8)
                old = deepcopy(answers)
                proposal = (2, inverse)
                self.assertEqual(confirm(proposal, answers), proposal)
                self.assertEqual(confirm(list(proposal), [pairs[0]]*n), proposal)
                self.assertEqual(answers, old)
                a, b = answers[-1]
                for bad in ((a, 1-b), (None, b), (a, None)):
                    self.assertIsNone(confirm(proposal, answers[:-1]+[bad]))
        for n in (0, 1, 7, 9, 15, 17):
            self.assertIsNone(confirm((0, False), [(1, 1)]*n))

    def test_malformed_input_cannot_confirm(self):
        for p in (None, True, (), (0,), (-1, False), (3, False), (False, False), (2, 0)):
            self.assertIsNone(confirm(p, self.agree))
        for bad in ((True, 1), (-1, 0), (2, 1), (1., 1), ("1", 1), (0,), (0, 0, 0)):
            rows = self.agree[:7]+[bad]
            with self.assertRaises(ValueError):
                propose([self.mixed, self.mixed, rows])
            with self.assertRaises(ValueError):
                confirm((0, False), rows)
        for labels in (self.groups[:2], self.groups+[self.agree], self.groups[:2]+[self.mixed[1:]]):
            with self.assertRaises(ValueError):
                propose(labels)

    def test_antipode_then_largest_remaining_gaps(self):
        seen = [(3., 0., 0.)]
        candidates = [(0., 1., 0.), (0., -9., 0.), (-.1, 0., 0.),
                      (-.5, 1., 0.), (-1., .5, 0.)]
        old = deepcopy((seen, candidates))
        for count in range(6):
            self.assertEqual(choose(seen, candidates, count), [2,0,1,3,4][:count])
        self.assertEqual((seen, candidates), old)
        self.assertEqual(choose([], candidates, 2), [0,1])

    def test_close_cosines_break_ties_by_original_index(self):
        for axis in range(3):
            def at(angle):
                coords = [math.cos(angle), math.sin(angle)]
                coords.insert(axis, 0.)
                return tuple(coords)
            pool = [at(math.pi/2 - 1.e-14), at(-math.pi/2)]
            self.assertEqual(choose([at(0.)], pool, 1), [0])
            self.assertEqual(choose([at(0.)], [at(math.pi/2 - 1.e-7), pool[1]], 1), [1])

    def test_invalid_budget_plane_and_repeated_directions(self):
        seen = [(1., 1., 0.)]
        pool = [(2., 2., 0.), (0., 1., 0.)]
        self.assertEqual(choose(seen, pool, 1), [1])
        for count in (True, 1.0, -1, 2, 3):
            with self.assertRaises(ValueError):
                choose(seen, pool, count)
        for bad in ((0., 0., 0.), (0., 1., 1.), (0., 1., 0., 1.), (True, 0., 0.),
                    (math.nan, 0., 0.), (0., -math.inf, 0.)):
            with self.assertRaises(ValueError):
                choose(seen, [bad], 1)
