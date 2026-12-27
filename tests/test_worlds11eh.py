"""Integrity checks for the PT11EH texts, independent of model predictions."""
from collections import Counter
from unittest import TestCase

from scripts.worlds11eh import BINDINGS, CUES, OPEN, RESERVE, TERMS, TRAIN
from vibeweights.alias11ef import Lexicon
from vibeweights.triad11du import parse


def words(rows):
    return set(" ".join(rows).split())


class WorldsTest(TestCase):
    def test_code_names_change_together(self):
        Lexicon(TERMS, CUES, bytes(32))
        self.assertEqual((len(TERMS), len(CUES)), (4, 8))
        self.assertIs(type(BINDINGS), tuple)
        self.assertEqual(len(BINDINGS), 2)
        for mapping in BINDINGS:
            self.assertIs(type(mapping), dict)
            self.assertEqual(tuple(sorted(mapping)), CUES)
            self.assertEqual(Counter(mapping.values()), Counter(TERMS * 2))
            for a, b in (("bravery", "courage"), ("calm", "tranquility"),
                         ("delight", "joy"), ("freedom", "liberty")):
                self.assertEqual(mapping[a], mapping[b])
        for cue in CUES:
            self.assertNotEqual(BINDINGS[0][cue], BINDINGS[1][cue])

    def test_text_inventory(self):
        for split, size in ((TRAIN, 12), (RESERVE, 10)):
            self.assertIs(type(split), tuple)
            self.assertEqual(len(split), 2)
            for group in split:
                self.assertIs(type(group), tuple)
                self.assertEqual(len(group), size)
        self.assertIs(type(OPEN), tuple)
        self.assertEqual(len(OPEN), 10)
        rows = TRAIN[0] + TRAIN[1] + RESERVE[0] + RESERVE[1] + OPEN
        self.assertEqual(len(set(rows)), 54)
        for text in rows:
            self.assertRegex(text, r"\A[a-z]+( [a-z]+)+\Z")
        vocabulary = words(rows)
        self.assertFalse(vocabulary.intersection(TERMS + CUES))
        for word in vocabulary:
            with self.subTest(word=word):
                Lexicon(TERMS, (word,), bytes(4))
        for word in TERMS + CUES:
            frame = parse(f"with Ben as the {word} Amy greets Dan", ("Amy", "Ben", "Dan"))
            self.assertFalse(frame.blocked)
            self.assertEqual(frame.verb, "greets")
            self.assertEqual(frame.tokens.count(word), 1)

    def test_reserve_and_open_evidence(self):
        training = tuple(map(words, TRAIN))
        exclusive = tuple(training[i] - training[1-i] for i in range(2))
        for i, group in enumerate(RESERVE):
            for text in group[:8]:
                self.assertTrue(exclusive[i].intersection(text.split()), text)
                self.assertFalse(exclusive[1-i].intersection(text.split()), text)
            self.assertFalse(words(group[8:]).intersection(training[0] | training[1]))
        self.assertFalse(words(OPEN[:8]).intersection(exclusive[0] | exclusive[1]))
        for text in OPEN[-2:]:
            for domain in exclusive:
                self.assertEqual(len(domain.intersection(text.split())), 1)
        self.assertCountEqual(OPEN[-1].split(), OPEN[-2].split())
