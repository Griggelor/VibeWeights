"""Check the contrast course without invoking the learner or its tokenizer."""
from collections import Counter
from itertools import permutations
import unittest

from scripts.contrast11dz import lessons


class ContrastCourse(unittest.TestCase):
    def test_minimal_pairs(self):
        names = ('Amy', 'Ben', 'Clem')
        for order in permutations(names):
            a, b, c = order
            rows = lessons(a, 'helps', b, c)
            self.assertIsInstance(rows, tuple)
            self.assertEqual(len(rows), 48)
            self.assertEqual(len({t.lower() for t, _, _ in rows}), 48)
            counts = Counter()
            for left, right in zip(rows[::2], rows[1::2], strict=True):
                for text, actor, recipient in (left, right):
                    self.assertRegex(text, r'^[A-Za-z]+( [A-Za-z]+)*$')
                    words = text.split()
                    self.assertEqual(tuple(w for w in words if w in names), order)
                    predicates = [w for w in words if w not in names and
                                  w.lower().endswith('s') and w.lower() not in ('is', 'as')]
                    self.assertEqual(predicates, ['helps'], text)
                    self.assertIn(actor, names)
                    self.assertIn(recipient, names)
                    self.assertNotEqual(actor, recipient)
                self.assertNotEqual(left[1] == right[1], left[2] == right[2])
                diff = [(x, y) for x, y in zip(left[0].split(), right[0].split(), strict=True)
                        if x != y]
                self.assertEqual(len(diff), 1)
                counts[frozenset(diff[0])] += 1
            self.assertEqual(counts, {frozenset(pair): 8 for pair in (
                ('former', 'latter'), ('first', 'second'), ('left', 'right'))})

    def test_directed_events(self):
        # Reviewed label key, in cue order former/latter, first/second, left/right.
        # Each two-letter code names actor and recipient by their initials.
        key = (
            'AC BC', 'CA CB', 'AB AC', 'AC BC', 'CA CB', 'AC BC', 'BA CA', 'CA CB',
            'AC BC', 'AB AC', 'CB CA', 'BA CA', 'AC BC', 'CA CB', 'CA BA', 'CB CA',
            'AC BC', 'AC AB', 'CB CA', 'BA CA', 'BC AC', 'CA CB', 'CA BA', 'CA CB',
        )
        rows = lessons('Amy', 'greets', 'Ben', 'Clem')
        for index, expected in enumerate(key):
            pair = rows[index*2:index*2+2]
            lwords, rwords = (row[0].split() for row in pair)
            cue = next(x for x, y in zip(lwords, rwords, strict=True) if x != y)
            if cue in ('latter', 'second', 'right'):
                pair = pair[::-1]
            self.assertEqual(' '.join(x[0]+y[0] for _, x, y in pair), expected, pair)
            for text, _, _ in pair:
                self.assertEqual(text.split().count('greets'), 1)

    def test_repeated_person(self):
        for a, b, c in set(permutations(('Amy', 'Amy', 'Clem'))):
            with self.assertRaises(ValueError):
                lessons(a, 'helps', b, c)
