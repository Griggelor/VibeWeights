"""Independent checks for location contrasts and their annotations."""
from collections import Counter
from itertools import permutations
from unittest import TestCase

from scripts.quay11ei2 import scenes


class QuayTest(TestCase):
    def test_form(self):
        for a, b, c in permutations(("Nina", "Paul", "Zoe")):
            for v in ("salutes", "greets"):
                rows = scenes(a, v, b, c)
                self.assertIsInstance(rows, tuple)
                self.assertEqual(len(set(row[0] for row in rows)), 20)
                self.assertEqual(Counter(row[3] for row in rows), dict(place=8, direct=4, open=8))
                for text, actor, recipient, kind in rows:
                    words = text.split(' ')
                    for token in (a, b, c, v):
                        self.assertEqual(words.count(token), 1)
                    for word in words:
                        if word not in (a, b, c, v, 'as', 'is'):
                            self.assertRegex(word, r'^[a-z]*[a-rt-z]$')
                    if kind == 'open':
                        self.assertEqual((actor, recipient), (None, None))
                    elif kind == 'direct':
                        i = words.index(v)
                        self.assertEqual((actor, recipient), (words[i-1], words[i+1]))
                        self.assertEqual(words.count(words[-1]), 2)

    def test_role_switch(self):
        seen = Counter()
        for text, actor, recipient, kind in scenes('Amy', 'greets', 'Ben', 'Dan'):
            if kind != 'place':
                continue
            prefix, reference = text.split('the one ')
            location = reference.split(' greets')[0]
            first, second = prefix.split(' and ')
            self.assertEqual(('at the ' in first) + ('at the ' in second), 1)
            self.assertEqual(('by the ' in first) + ('by the ' in second), 1)
            self.assertNotEqual(location in first, location in second)
            target = 'Amy' if location in first else 'Ben'
            outbound = reference.endswith(' greets Dan')
            expected = (target, 'Dan') if outbound else ('Dan', target)
            self.assertEqual((actor, recipient), expected)
            seen['at the ' in first, outbound, target] += 1
        self.assertEqual(len(seen), 8)
