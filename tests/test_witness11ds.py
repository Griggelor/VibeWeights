"""Independent checks for the PT11DS report inventory and direction labels."""

import unittest

from scripts.contrast11dr import WORDS as DR
from scripts.holdout11dm import WORDS as DM
from scripts.transfer11dq import WORDS as DQ
from scripts.witness11ds import WORDS, reports


class WitnessDSTest(unittest.TestCase):
    def test_inventory(self):
        self.assertIsInstance(WORDS, tuple)
        words = {w for v, n in WORDS for w in (v, n)}
        self.assertEqual(len(WORDS), 10)
        self.assertEqual(len(words), 20)
        self.assertTrue(words.isdisjoint(w for pair in DM + DQ + DR for w in pair))
        for w in words:
            self.assertRegex(w, r"^[a-z]+s\Z")

    def test_surface_and_reversal(self):
        unique = set()
        swap = {"Erik": "Dora", "Dora": "Erik"}
        for v, n in WORDS:
            forward = reports("Erik", v, "Dora", n)
            reverse = reports("Dora", v, "Erik", n)
            self.assertIsInstance(forward, tuple)
            self.assertEqual(len(forward), 12)
            for original, flipped in zip(forward, reverse, strict=True):
                self.assertIsInstance(original, tuple)
                first, second, decision = original
                self.assertIs(type(decision), bool)
                self.assertIs(flipped[2], decision)
                for text, other in zip((first, second), flipped[:2], strict=True):
                    self.assertRegex(text, r"^[A-Za-z]+(?: [A-Za-z]+)*\Z")
                    tokens = text.split()
                    for w in ("Erik", "Dora", v, n):
                        self.assertEqual(tokens.count(w), 1)
                    self.assertEqual({w for w in tokens if w.islower() and w.endswith("s")}
                                     - {"as", "is"}, {v, n})
                    self.assertEqual(" ".join(swap.get(w, w) for w in tokens), other)
                    unique.update((text, other))
        self.assertEqual(len(unique), 480)

    def test_independent_readings(self):
        # Each column is annotated separately. A sign encodes the actor,
        # zero means no direct observation of the requested two people.
        left = (1, 1, 1, 1, 1, 1, 0, 0, 1, 1, 1, -1)
        right = (1, 1, 1, 1, 1, 1, 0, 0, 0, 0, -1, 1)
        unsupported = {
            (6, 0): "cannot tell whether", (6, 1): "unclear if",
            (7, 0): "is not Dora", (7, 1): "a stranger instead of Dora",
            (8, 1): "heard a rumor", (9, 1): "a friend of Dora",
        }
        for v, n in WORDS:
            special = {
                (2, 0): f"Dora is the very person whom Erik {v}",
                (4, 0): f"the one who {v} Dora is none other than Erik",
                (9, 0): f"Dora is the one whom Erik {v}",
                (11, 1): f"The one whom Erik {v} right here near the {n} is Dora",
            }
            for i, (x, y, label) in enumerate(reports("Erik", v, "Dora", n)):
                self.assertIs(label, left[i] == right[i] != 0)
                for j, (text, direction) in enumerate(((x, left[i]), (y, right[i]))):
                    if direction == 0:
                        self.assertIn(unsupported[i, j], text)
                    elif (i, j) in special:
                        self.assertIn(special[i, j], text)
                    else:
                        order = [w for w in text.split() if w in ("Erik", "Dora", v)]
                        self.assertEqual(order, ["Erik", v, "Dora"] if direction == 1
                                         else ["Dora", v, "Erik"])
