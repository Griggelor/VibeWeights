"""Corpus-only checks for the second independent person inventory."""
from unittest import TestCase

from scripts import aliases11ef, other11ef2
from vibeweights.attribute11ea import _CONNECTORS
from vibeweights.reader11dm import _HAZARDS
from vibeweights.triad11du import parse


class OtherInventoryTest(TestCase):
    def test_sizes_and_disjointness(self):
        pairs, unknown = other11ef2.PAIRS, other11ef2.UNKNOWN
        self.assertIs(type(pairs), tuple)
        self.assertIs(type(unknown), tuple)
        self.assertEqual(len(pairs), 24)
        self.assertEqual(len(unknown), 12)
        for pair in pairs:
            self.assertIs(type(pair), tuple)
            self.assertEqual(len(pair), 2)
        words = tuple(w for pair in pairs for w in pair) + unknown
        prior = {w for pair in aliases11ef.PAIRS for w in pair}.union(aliases11ef.UNKNOWN)
        self.assertEqual(len(set(words)), 60)
        self.assertEqual(set(words).intersection(prior), set())

    def test_lexical_contract_and_parsing(self):
        markers = set('first second third former latter last left right middle next previous '
                      'earlier later front back above below upper lower nearest farthest'.split())
        for word in (*other11ef2.UNKNOWN, *(w for pair in other11ef2.PAIRS for w in pair)):
            with self.subTest(word=word):
                self.assertIs(type(word), str)
                self.assertRegex(word, r'\A[a-z]{1,64}\Z')
                self.assertFalse(word.endswith('s'))
                self.assertNotIn(word, _HAZARDS | _CONNECTORS | markers)
                frame = parse(f'with Ben as the {word} Amy greets Dan', ('Amy', 'Ben', 'Dan'))
                self.assertFalse(frame.blocked)
                self.assertEqual(frame.verb, 'greets')
                self.assertEqual(frame.tokens.count(word), 1)
