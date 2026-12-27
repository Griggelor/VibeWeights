"""PT11EF inventory only. No weights, tokenizer, or scoring code."""

from unittest import TestCase

from scripts.aliases11ef import PAIRS, UNKNOWN
from vibeweights.reader11dm import _HAZARDS


class AliasCorpusTest(TestCase):
    def test_inventory(self):
        self.assertIs(type(PAIRS), tuple)
        self.assertIs(type(UNKNOWN), tuple)
        self.assertEqual(len(PAIRS), 24)
        self.assertEqual(len(UNKNOWN), 12)
        for pair in PAIRS:
            self.assertIs(type(pair), tuple)
            self.assertEqual(len(pair), 2)
        words = tuple(word for pair in PAIRS for word in pair) + UNKNOWN
        self.assertEqual(len(set(words)), 60)
        for word in words:
            self.assertIs(type(word), str)
            self.assertRegex(word, r'\A[a-z]{1,64}\Z')
            self.assertFalse(word.endswith('s'))
            self.assertNotIn(word, _HAZARDS)
