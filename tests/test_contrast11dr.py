"""Form, direction and semantic interventions in the reserved PT11DR set."""

from collections import Counter
import unittest

from scripts.contrast11dr import WORDS, pairs
from scripts.holdout11dm import WORDS as DM
from scripts.transfer11dq import WORDS as DQ


class ContrastDRTest(unittest.TestCase):
    def test_inventory(self):
        self.assertIsInstance(WORDS, tuple)
        self.assertEqual(len(WORDS), 12)
        words = {word for v, n in WORDS for word in (v, n)}
        self.assertEqual(len(words), 24)
        self.assertTrue(words.isdisjoint(word for row in DM + DQ for word in row))
        for word in words:
            self.assertRegex(word, r"^[a-z]+s\Z")

    def test_format_and_reversal(self):
        unique = set()
        swap = {"Iris": "Noel", "Noel": "Iris"}
        for v, n in WORDS:
            forward = pairs("Iris", v, "Noel", n)
            reverse = pairs("Noel", v, "Iris", n)
            self.assertIsInstance(forward, tuple)
            self.assertEqual(len(forward), 8)
            for original, flipped in zip(forward, reverse, strict=True):
                self.assertIsInstance(original, tuple)
                self.assertEqual(len(original), 2)
                for text, other in zip(original, flipped, strict=True):
                    self.assertRegex(text, r"^[A-Za-z]+(?: [A-Za-z]+)*\Z")
                    tokens = text.split()
                    for w in ("Iris", "Noel", v, n):
                        self.assertEqual(tokens.count(w), 1)
                    self.assertEqual({w for w in tokens if w.islower() and w.endswith("s")}
                                     - {"as", "is"}, {v, n})
                    self.assertEqual(" ".join(swap.get(w, w) for w in tokens), other)
                    unique.update((text, other))
        self.assertEqual(len(unique), 384)

    def test_direction_and_intervention(self):
        for v, n in WORDS:
            changes = (
                ("Bob rather than the guide", "the guide rather than Bob"),
                ("Alice and not the driver", "the driver and not Alice"),
                ("Bob is the one", "Bob is not the one"),
                ("is Alice", "is probably Alice"),
                ("can see", "can only imagine"),
                ("visitor is Bob", "visitor might be Bob"),
                (f"the pilot is near the {n} Alice {v} Bob",
                 f"Bob is near the {n} Alice {v} the pilot"),
                ("really", "never"),
            )
            for i, (pos, neg) in enumerate(pairs("Alice", v, "Bob", n)):
                order = [w for w in pos.split() if w in {"Alice", v, "Bob"}]
                expected = {2: ["Bob", "Alice", v], 3: [v, "Bob", "Alice"]}
                self.assertEqual(order, expected.get(i, ["Alice", v, "Bob"]))
                before, after = changes[i]
                self.assertEqual(pos.count(before), 1)
                self.assertEqual(pos.replace(before, after), neg)
                if i in (0, 1, 6):
                    self.assertEqual(Counter(pos.split()), Counter(neg.split()))
