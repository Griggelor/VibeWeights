"""Semantic keys and structural separation for the second DZ transfer set."""
from itertools import permutations
import unittest

from scripts.contrast11dz import lessons
from scripts.transfer11dz import probes


class TransferTest(unittest.TestCase):
    def test_masked_separation(self):
        names = ('Amy', 'Ben', 'Clem')

        def masked(rows, verb):
            return {tuple('#' if word in names else '*' if word == verb else word.lower()
                          for word in text.split()) for text, _, _ in rows}

        known = masked(lessons('Amy', 'helps', 'Ben', 'Clem'), 'helps')
        self.assertEqual(len(known), 48)
        for a, b, c in permutations(names):
            rows = probes(a, 'greets', b, c)
            self.assertIsInstance(rows, tuple)
            self.assertEqual(len(rows), 24)
            unseen = masked(rows, 'greets')
            self.assertEqual(len(unseen), 24)
            self.assertFalse(unseen & known)

    def test_roles_and_order(self):
        names = ('Amy', 'Ben', 'Clem')
        # Directed events in mention order, independently of parameter names.
        # Keys within a pair follow former/latter, first/second or left/right.
        keys = (
            ('13 23', '21 31', '31 32', '12 13'),
            ('31 32', '31 21', '13 12', '13 23'),
            ('31 21', '13 12', '13 23', '31 32'),
        )
        cues = (('former', 'latter'), ('first', 'second'), ('left', 'right'))
        for a, b, c in permutations(names):
            rows = probes(a, 'helps', b, c)
            for i, (left, right) in enumerate(zip(rows[::2], rows[1::2], strict=True)):
                group, item = divmod(i, 4)
                for text, actor, recipient in (left, right):
                    self.assertRegex(text, r'^[A-Za-z]+( [A-Za-z]+)*$')
                    words = text.split()
                    order = [w for w in words if w in names]
                    self.assertCountEqual(order, names)
                    self.assertEqual([w for w in words if w not in names and
                                      w.lower().endswith('s') and w.lower() not in ('is', 'as')],
                                     ['helps'])
                changes = [(x, y) for x, y in zip(left[0].split(), right[0].split(), strict=True)
                           if x != y]
                self.assertEqual(len(changes), 1)
                self.assertCountEqual(changes[0], cues[group])
                pair = (left, right) if changes[0] == cues[group] else (right, left)
                observed = [''.join(str(order.index(name)+1) for name in row[1:]) for row in pair]
                self.assertEqual(observed, keys[group][item].split(), pair)

    def test_invalid_roster(self):
        for a, b, c in set(permutations(('Amy', 'Amy', 'Ben'))):
            with self.assertRaises(ValueError):
                probes(a, 'helps', b, c)
