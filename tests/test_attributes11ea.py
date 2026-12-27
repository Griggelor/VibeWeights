"""Check the transfer inventory without a trained reader."""
from itertools import permutations
import unittest

from scripts.attributes11ea import probes


class AttributeTest(unittest.TestCase):
    def test_inventory(self):
        names = ('Amy', 'Ben', 'Clem')
        for a, b, c in permutations(names):
            rows = probes(a, 'helps', b, c)
            self.assertIsInstance(rows, tuple)
            self.assertEqual(len(rows), 24)
            masks = set()
            for text, actor, recipient in rows:
                self.assertRegex(text, r'^[A-Za-z]+( [A-Za-z]+)*$')
                words = text.split()
                self.assertCountEqual([w for w in words if w in names], names)
                tokens = ['#' if w in names else w.lower() for w in words]
                self.assertEqual([w for w in tokens if w.endswith('s') and w not in ('is', 'as')],
                                 ['helps'], text)
                self.assertFalse(set(tokens) & set('first second left right former latter'.split()))
                masks.add(tuple(tokens))
                self.assertIn((actor, recipient), set(permutations(names, 2)))
            self.assertEqual(len(masks), 24)

    def test_reference_binding(self):
        # The two labels, in order of assignment, and the names holding them.
        # The last field records which role the repeated word identifies.
        a, b, c = 'Amy', 'Ben', 'Clem'
        key = (
            ('tailor dentist', a, b, c, 'recipient'),
            ('poet farmer', b, c, a, 'actor'),
            ('diver painter', c, b, a, 'recipient'),
            ('singer violinist', a, c, b, 'actor'),
            ('green blue', c, a, b, 'recipient'),
            ('red black', b, a, c, 'actor'),
            ('miner sailor', b, a, c, 'actor'),
            ('judge doctor', a, c, b, 'recipient'),
            ('white yellow', c, b, a, 'actor'),
            ('silk wool', a, c, b, 'recipient'),
            ('florist barber', a, b, c, 'both'),
            ('sculptor dancer', b, c, a, 'both'),
        )
        rows = probes(a, 'greets', b, c)
        for i, (words, x, y, other, role) in enumerate(key):
            holders = dict(zip(words.split(), (x, y), strict=True))
            pair = rows[2*i:2*i+2]
            left, right = (row[0].split() for row in pair)
            changed = [j for j, (u, w) in enumerate(zip(left, right, strict=True)) if u != w]
            self.assertEqual(len(changed), 2 if role == 'both' else 1)
            for j in changed:
                self.assertEqual({left[j], right[j]}, set(holders))
            for text, actor, recipient in pair:
                tokens = text.split()
                self.assertEqual(tokens.count('greets'), 1)
                fixed = [w for j, w in enumerate(tokens) if j not in changed]
                self.assertEqual([w for w in fixed if w in holders or w in (x, y)],
                                 [x, words.split()[0], y, words.split()[1]])
                refs = [holders[tokens[j]] for j in changed]
                if role == 'both':
                    self.assertLess(changed[0], tokens.index('greets'))
                    self.assertGreater(changed[1], tokens.index('greets'))
                    self.assertEqual((actor, recipient), tuple(refs))
                elif role == 'actor':
                    self.assertEqual((actor, recipient), (refs[0], other))
                else:
                    self.assertEqual((actor, recipient), (other, refs[0]))

    def test_duplicate_names(self):
        for a, b, c in set(permutations(('Amy', 'Amy', 'Clem'))):
            with self.assertRaises(ValueError):
                probes(a, 'helps', b, c)
