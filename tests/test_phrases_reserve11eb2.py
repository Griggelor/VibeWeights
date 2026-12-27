"""Check the unopened phrase inventory without a reader or any learned state."""
from itertools import permutations
from unittest import TestCase

from scripts.phrases11eb2 import probes


# Word, positive endpoints, incidental endpoints. Letters denote input slots.
CASES = (
    ('quay', 'ac', 'cb'), ('fountain', 'bc', 'ba'),
    ('cabin', 'ba', 'ca'), ('orchard', 'bc', 'ba'),
    ('tailor', 'cb', 'ca'), ('gardener', 'ab', 'bc'),
    ('carpenter', 'cb', 'cb'), ('pilot', 'ac', 'ac'),
    ('purple', 'ab', 'ac'), ('red', 'bc', 'bc'),
    ('white', 'ca', 'ba'), ('blue', 'ba', 'bc'),
)


class PhraseReserve(TestCase):
    def test_inventory(self):
        canonical = None
        for names in permutations(('Ella', 'Ivan', 'Lou')):
            slots = dict(zip('abc', names))
            for verb in ('salutes', 'comforts'):
                rows = probes(names[0], verb, names[1], names[2])
                self.assertIs(type(rows), tuple)
                self.assertEqual(len(rows), 24)
                masked = []
                for i, (text, actor, recipient, reference) in enumerate(rows):
                    cue, positive, incidental = CASES[i//2]
                    expected = incidental if i % 2 else positive
                    self.assertIs(reference, i % 2 == 0)
                    self.assertEqual((actor, recipient), tuple(slots[x] for x in expected))
                    self.assertRegex(text, r'\A[A-Za-z]+( [A-Za-z]+)*\Z')
                    words = text.split()
                    for token in (*names, verb):
                        self.assertEqual(words.count(token), 1)
                    self.assertEqual(words.count(cue), 2)
                    for token in words:
                        if token not in names:
                            self.assertTrue(token.islower())
                        if token.endswith('s'):
                            self.assertIn(token, (verb, 'is', 'as'))
                        self.assertNotIn(token, ('no', 'not', 'never', 'neither', 'nor',
                                                 'without', 'nobody', 'nothing', 'none'))
                    masked.append(tuple('#' if t in names else '*' if t == verb else t
                                        for t in words))
                self.assertEqual(len(set(masked)), 24)
                if canonical is None:
                    canonical = masked
                self.assertEqual(masked, canonical)

    def test_repeated_identity(self):
        with self.assertRaises(ValueError):
            probes('Ada', 'greets', 'Bo', 'Ada')
