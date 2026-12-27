"""Check role contrasts independently of the evaluated reader."""

from collections import Counter
import unittest

from scripts.contrast11dr import WORDS as DR
from scripts.rivals11dt import WORDS, pairs
from scripts.witness11ds import WORDS as DS


class RivalsDTTest(unittest.TestCase):
    def test_inventory(self):
        self.assertIsInstance(WORDS, tuple)
        words = {word for v, n in WORDS for word in (v, n)}
        self.assertEqual(len(WORDS), 8)
        self.assertEqual(len(words), 16)
        self.assertTrue(words.isdisjoint(w for pair in DR + DS for w in pair))
        for word in words:
            self.assertRegex(word, r"^[a-z]+s\Z")

    def test_reversal_and_vocabulary(self):
        unique = set()
        swap = {"Leon": "Maya", "Maya": "Leon"}
        for v, n in WORDS:
            forward = pairs("Leon", v, "Maya", n)
            reverse = pairs("Maya", v, "Leon", n)
            self.assertIsInstance(forward, tuple)
            self.assertEqual(len(forward), 8)
            for original, flipped in zip(forward, reverse, strict=True):
                self.assertIsInstance(original, tuple)
                positive, negative = original
                self.assertEqual(Counter(positive.split()), Counter(negative.split()))
                for text, other in zip(original, flipped, strict=True):
                    self.assertRegex(text, r"^[A-Za-z]+(?: [A-Za-z]+)*\Z")
                    tokens = text.split()
                    for word in ("Leon", "Maya", v, n):
                        self.assertEqual(tokens.count(word), 1)
                    self.assertEqual({w for w in tokens if w.islower() and w.endswith("s")}
                                     - {"as", "is"}, {v, n})
                    self.assertEqual(" ".join(swap.get(w, w) for w in tokens), other)
                    unique.update((text, other))
        self.assertEqual(len(unique), 256)

    def test_participant_replacement(self):
        for v, n in WORDS:
            # Positive role cues are annotated separately. Each negative must
            # exchange precisely one named participant with the outsider.
            checks = (
                ("Leon", "the coach", f"Leon rather than the coach {v} Maya"),
                ("Maya", "the referee", f"Leon {v} Maya instead of the referee"),
                ("Leon", "the porter", f"away on a break Leon {v} Maya"),
                ("Maya", "the clerk", f"person Leon {v} close to the {n} is Maya"),
                ("Leon", "the guard", f"Leon in place of the guard {v} Maya"),
                ("Maya", "the cook", f"at home Leon {v} Maya"),
                ("Leon", "the captain", f"who {v} Maya next to the {n} is Leon"),
                ("Maya", "the nurse", f"it is Maya whom Leon {v}"),
            )
            for (p, q), (name, rival, cue) in zip(pairs("Leon", v, "Maya", n),
                                                  checks, strict=True):
                self.assertIn(cue, p)
                self.assertEqual(p.count(rival), 1)
                swapped = p.replace(name, "@").replace(rival, name).replace("@", rival)
                self.assertEqual(swapped, q)
