"""Vocabulary separation, surface ambiguity and independent checks of agent order."""
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distractors11dj import TRAIN_NOUNS, TEST_NOUNS, TEST_VERBS, forms
from paraphrases11dc import TOPICS as DC
from paraphrases11df import TOPICS as DF
from relations11cz import TRAIN
from vibeweights.roles11dg import RoleReader


class Distractors(unittest.TestCase):
    def test_vocabulary_is_separate_and_has_matching_suffixes(self):
        for words in (TRAIN_NOUNS, TEST_NOUNS, TEST_VERBS):
            self.assertIsInstance(words, tuple)
            self.assertEqual(len(words), 32)
            for word in words:
                self.assertRegex(word, r'^[a-z]{2,31}s\Z')
        selected = set(TRAIN_NOUNS + TEST_NOUNS + TEST_VERBS)
        self.assertEqual(len(selected), 96)
        old = {w for topic in DC + DF for w in topic[1:]}
        self.assertEqual(len(old), 160)
        old.update(w for row in TRAIN for w in row[2:])
        self.assertFalse(selected & (old | {'is', 'as'}))

    def test_all_forms_in_both_directions(self):
        reader = RoleReader((2, 1, 2), frozenset({"s"}), frozenset({"is", "as"}))
        names = ('Leo', 'Pia')
        for (a, b), verb, noun in product((names, names[::-1]), TEST_VERBS, TRAIN_NOUNS + TEST_NOUNS):
            group = forms(a, verb, b, noun)
            self.assertIsInstance(group, tuple)
            self.assertEqual((len(group), len(set(group))), (4, 4))
            before = reversed_names = 0
            placements = set()
            for text in group:
                self.assertRegex(text, r'^[A-Za-z]+(?: [A-Za-z]+)*\Z')
                words = text.split()
                for token in (a, b, noun, verb):
                    self.assertEqual(words.count(token), 1)
                candidates = [w for w in words if w.islower() and w.endswith('s') and w not in ('is', 'as')]
                self.assertCountEqual(candidates, (noun, verb))
                n, v, agent, obj = map(words.index, (noun, verb, a, b))
                self.assertNotIn(words[n-1].lower(), ('a', 'an', 'the'))
                before += n < v
                reversed_names += obj < agent
                place = int(agent < v) + int(obj < v)
                placements.add(place)
                self.assertEqual(agent < obj, place == 1)
                self.assertEqual(reader.read(text, names, verb), (a, verb, b))
                self.assertIsNone(reader.discover(text, names))
            self.assertEqual((before, reversed_names, placements), (2, 2, {0, 1, 2}))
