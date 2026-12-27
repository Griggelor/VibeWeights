"""Surface invariants and hand-checked readings for PT11DG role variants."""
from collections import Counter
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import utterances11dg as speech


class Utterances(unittest.TestCase):
    def test_inventory_and_word_boundaries(self):
        for a, verb, b in (("Ann", "assists", "Anna"), ("Mo", "follows", "Jo"),
                           ("Al", "calls", "Cal"), ("Eve", "observes", "Evan")):
            seen = set()
            for group in (speech.teach, speech.holdout):
                lines = group(a, verb, b)
                self.assertIsInstance(lines, tuple)
                self.assertEqual(len(lines), 6)
                orders = Counter()
                for text in lines:
                    self.assertRegex(text, r"^[A-Za-z]+( [A-Za-z]+)*$")
                    words = text.split()
                    self.assertLessEqual(len(words), 18)
                    for word in (a, verb, b):
                        self.assertEqual(words.count(word), 1)
                    orders[words.index(a) < words.index(b)] += 1
                    self.assertNotIn(text, seen)
                    seen.add(text)
                self.assertEqual(orders, {True: 3, False: 3})
            self.assertEqual(len(seen), 12)

    def test_role_exchange_changes_only_the_names(self):
        for group in (speech.teach, speech.holdout):
            forward = group("Mia", "guides", "Leo")
            backward = group("Leo", "guides", "Mia")
            self.assertTrue(set(forward).isdisjoint(backward))
            swap = {"Mia": "Leo", "Leo": "Mia"}
            self.assertEqual(backward, tuple(" ".join(swap.get(w, w) for w in t.split()) for t in forward))

    def test_hand_checked_readings(self):
        # The subject is Ben, even where Ada precedes it. Both final positions
        # of a relative clause must be represented in the held-out material.
        self.assertEqual(set(speech.teach("Ben", "greets", "Ada")), {
            "Ben greets Ada", "Ada is someone Ben greets",
            "It is Ben who greets Ada", "It is Ada whom Ben greets",
            "Ben is the one who greets Ada", "Ada is the one Ben greets"})
        self.assertEqual(set(speech.holdout("Ben", "greets", "Ada")), {
            "The individual Ben greets is Ada", "The individual who greets Ada is Ben",
            "In this scene Ben greets Ada", "Ada is precisely the person that Ben greets",
            "A closer look reveals that Ben greets Ada",
            "It turns out to be Ada whom Ben greets"})


if __name__ == "__main__":
    unittest.main()
