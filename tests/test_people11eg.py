"""Check the PT11EG person inventory independently of model vocabulary."""
from unittest import TestCase

from scripts import aliases11ef, novel11ef3, other11ef2, people11eg
from vibeweights.attribute11ea import _CONNECTORS
from vibeweights.reader11dm import _HAZARDS
from vibeweights.triad11du import parse


def inventory(module):
    return tuple(word for pair in module.PAIRS for word in pair) + module.UNKNOWN


class PeopleInventoryTest(TestCase):
    def test_inventory_and_separation(self):
        pairs, unknown = people11eg.PAIRS, people11eg.UNKNOWN
        self.assertIs(type(pairs), tuple)
        self.assertIs(type(unknown), tuple)
        self.assertEqual(len(pairs), 16)
        self.assertEqual(len(unknown), 8)
        for pair in pairs:
            self.assertIs(type(pair), tuple)
            self.assertEqual(len(pair), 2)
        old = set(inventory(aliases11ef) + inventory(other11ef2) + inventory(novel11ef3))
        words = set(inventory(people11eg))
        self.assertEqual(len(old), 180)
        self.assertEqual(len(words), 40)
        self.assertEqual(words & old, set())

    def test_lexical_contract_and_parsing(self):
        markers = set('first second third former latter last left right middle next previous '
                      'earlier later front back above below upper lower nearest farthest'.split())
        for word in inventory(people11eg):
            with self.subTest(word=word):
                self.assertIs(type(word), str)
                self.assertRegex(word, r'\A[a-z]{1,64}\Z')
                self.assertFalse(word.endswith('s'))
                self.assertNotIn(word, _HAZARDS | _CONNECTORS | markers)
                for text in (f'with Ben as the {word} Amy greets Dan',
                             f'while Dan is away Amy greets the {word} near Ben'):
                    frame = parse(text, ('Amy', 'Ben', 'Dan'))
                    self.assertFalse(frame.blocked)
                    self.assertEqual(frame.verb, 'greets')
                    self.assertEqual(frame.tokens.count(word), 1)
