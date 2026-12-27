"""Check teaching vocabulary, exclusions and held out sentence separation."""
from unittest import TestCase

from scripts.contextmore11eh2 import EXTRA, NEUTRAL, NEW
from scripts.worlds11eh import CUES, OPEN, RESERVE, TERMS, TRAIN


def flatten(groups):
    return tuple(sentence for group in groups for sentence in group)


class ContextMoreTest(TestCase):
    def test_inventory(self):
        for groups, size in ((EXTRA, 8), (NEW, 10)):
            self.assertIsInstance(groups, tuple)
            self.assertEqual(len(groups), 2)
            for group in groups:
                self.assertIsInstance(group, tuple)
                self.assertEqual(len(group), size)
        self.assertIsInstance(NEUTRAL, tuple)
        self.assertEqual(len(NEUTRAL), 10)
        sentences = flatten(EXTRA + NEW) + NEUTRAL
        previous = flatten(TRAIN + RESERVE) + OPEN
        self.assertEqual(len(set(sentences)), 46)
        self.assertFalse(set(sentences).intersection(previous))
        for sentence in sentences:
            with self.subTest(sentence=sentence):
                self.assertRegex(sentence, r'\A[a-z]+(?: [a-z]+)+\Z')
                self.assertFalse(set(sentence.split()).intersection(CUES + TERMS))

    def test_teaching_balance(self):
        known = [set(' '.join(group).split()) for group in TRAIN]
        for index, group in enumerate(EXTRA):
            specific = known[index] - known[1 - index]
            words = [set(sentence.split()) for sentence in group]
            self.assertEqual(sum(w.isdisjoint(known[0] | known[1]) for w in words), 4)
            self.assertEqual(sum(bool(w & specific) for w in words), 4)
            self.assertTrue(all(w.isdisjoint(known[1 - index] - known[index]) for w in words))
