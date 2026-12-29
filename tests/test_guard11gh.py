"""Reconstruct the effect of overlapping GH removals and verify published revisions."""
from dataclasses import replace
from itertools import permutations, product
from unittest import TestCase

from vibeweights.specialists11gh import Expert, Team, pin


class ScopeGuard(TestCase):
    def setUp(self):
        self.home = Expert.build('local', 'own', {'a': (1, 0), 'b': (0, 1)})
        self.one = Expert.build('one', 'shared', {'a': (1, 1), 'b': (1, 1)})
        self.two = Expert.build('two', 'shared', {'a': (1, 1), 'b': (1, 1)})
        self.other = Expert.build('three', 'other', {'a': (-1, 1), 'b': (0, 1)})
        self.team = Team.build('site', (self.one, self.two, self.other), self.home)

    def test_revision_cannot_predate_committed_restrictions(self):
        for state in (self.team.remove_role('one', 'a'), self.team.remove_source('one'),
                      self.team.remove_weight('one', 'b', 0)):
            with self.subTest(state=state), self.assertRaises(ValueError):
                replace(state, revision=0)

    def test_shared_source_has_one_share_before_and_after_removal(self):
        # Shared a=(1,1) has trust 1/2 and L1-normalized weight (1/2,1/2).
        # The third source is opposed for a but fully trusted for b.
        self.assertEqual(self.team.coefficients('a'), (500000, 250000))
        self.assertEqual(self.team.coefficients('b'), (250000, 1500000))
        self.assertEqual(self.team.coefficients('a', group=False), (750000, 500000))
        single = self.team.remove_source('one')
        self.assertEqual(single.coefficients('a'), self.team.coefficients('a'))
        self.assertEqual(single.coefficients('b'), self.team.coefficients('b'))

    def test_independent_late_removals_commute_with_local_update(self):
        # Reconstruct the surviving experts by hand without the removal operations.
        surviving = Expert.build('two', 'shared', {'b': (1, 0)})
        later = Expert.build('local', 'own', {'a': (1, -3), 'b': (3, 1)})
        reference = Team.build('site', (surviving, self.other), later)
        edits = (lambda t: t.learn((('a', (0, 1), -3), ('b', (1, 0), 3))),
                 lambda t: t.remove_source('one'), lambda t: t.remove_role('two', 'a'),
                 lambda t: t.remove_weight('two', 'b', 1))
        tasks = tuple(product('ab', product((-1, 0, 1), repeat=2)))
        encodings = set()
        for sequence in permutations(edits):
            current = self.team
            for operation in sequence:
                previous = current.pack()
                raw = operation(current).pack()
                with self.assertRaises(ValueError):
                    Team.restore(previous, pin(raw))
                current = Team.restore(raw, pin(raw))
            self.assertEqual(current.local, later)
            self.assertEqual(current.solve(tasks), reference.solve(tasks))
            self.assertEqual(current.revision, 4)
            self.assertEqual(current.retired, ('one',))
            encodings.add(current.pack())
        self.assertEqual(len(encodings), 1)
