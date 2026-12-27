"""Audit wording and intended roles without using a model or its routing code."""

from collections import Counter
from itertools import permutations
import unittest

from scripts.incidental11ea import probes


NAMES = ('Nina', 'Paul', 'Zoe')
# Each independently annotated scene has two repeated content words.
# The fragments also pin the grammatical evidence for both participants.
SCENES = {
    ('hall', 'door'): ('Nina', 'Paul', 'Nina salutes Paul'),
    ('stone', 'garden'): ('Paul', 'Zoe', 'Paul salutes Zoe'),
    ('tall', 'pond'): ('Zoe', 'Nina', 'Zoe salutes Nina'),
    ('quiet', 'cafe'): ('Paul', 'Nina', 'Paul salutes Nina'),
    ('lake', 'wooden'): ('Nina', 'Zoe', 'Nina salutes Zoe'),
    ('fair', 'stall'): ('Zoe', 'Paul', 'Zoe salutes Paul'),
    ('green', 'camp'): ('Zoe', 'Nina', 'it is Zoe who salutes Nina'),
    ('narrow', 'ridge'): ('Nina', 'Zoe', 'Zoe is the one whom Nina salutes'),
    ('brick', 'river'): ('Nina', 'Paul', 'the one who salutes Paul on a brick bridge over the river is Nina'),
    ('village', 'white'): ('Zoe', 'Paul', 'Paul is the one Zoe salutes'),
    ('round', 'library'): ('Paul', 'Nina', 'it is Nina whom Paul salutes'),
    ('clock', 'station'): ('Paul', 'Zoe', 'The one Paul salutes beneath a clock at the station is Zoe'),
}


class IncidentalTest(unittest.TestCase):
    def test_explicit_roles_and_scenery(self):
        seen = set()
        for verb in ('salutes', 'interviews'):
            for names in permutations(NAMES):
                a, b, c = names
                rows = probes(a, verb, b, c)
                self.assertIsInstance(rows, tuple)
                self.assertEqual(len(rows), 12)
                rename = {a: 'Nina', b: 'Paul', c: 'Zoe', verb: 'salutes'}
                remaining = set(SCENES)
                for row in rows:
                    self.assertIsInstance(row, tuple)
                    text, actor, recipient = row
                    self.assertRegex(text, r'^[A-Za-z]+(?: [A-Za-z]+)*\Z')
                    words = text.split()
                    for token in (*NAMES, verb):
                        self.assertEqual(words.count(token), 1)
                    counts = Counter(text.lower().split())
                    self.assertTrue(counts.keys().isdisjoint(
                        ('first', 'second', 'left', 'right', 'former', 'latter')))
                    self.assertEqual({w for w in counts if w.endswith('s')} - {'is', 'as'}, {verb})
                    matches = [pair for pair in SCENES if all(counts[w] == 2 for w in pair)]
                    self.assertEqual(len(matches), 1)
                    pair, = matches
                    remaining.remove(pair)
                    x, y, fragment = SCENES[pair]
                    self.assertEqual((rename[actor], rename[recipient]), (x, y))
                    self.assertIn(fragment, ' '.join(rename.get(w, w) for w in words))
                    seen.add(text)
                self.assertFalse(remaining)
        self.assertEqual(len(seen), 144)

    def test_colliding_people(self):
        for names in (('Nina', 'Nina', 'Zoe'), ('Nina', 'Paul', 'Nina'), ('Nina', 'Paul', 'Paul')):
            a, b, c = names
            with self.assertRaises(ValueError):
                probes(a, 'salutes', b, c)
