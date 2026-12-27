"""Audit DW accounts against human annotations and the independently held DU set."""

from itertools import permutations
import unittest

from scripts.holdout11du import WORDS, triples as first
from scripts.second11dw import triples as second


NAMES = ("Nina", "Paul", "Zoe")

# Directed events keyed by the wording of the second account, independent of order.
ANNOTATED = {
    "At midday with Zoe away it is Paul whom Nina salutes": ("Nina", "Paul"),
    "In plain sight of Nina it is Paul who salutes Zoe": ("Paul", "Zoe"),
    "Zoe salutes Nina only a step from Paul": ("Zoe", "Nina"),
    "At the entrance the one who salutes Nina is Paul rather than Zoe": ("Paul", "Nina"),
    "Today Nina salutes Zoe rather than Paul": ("Nina", "Zoe"),
    "The one who salutes Paul before the return of Nina is Zoe": ("Zoe", "Paul"),
    "Nina is the one Zoe salutes on film recorded by Paul": ("Zoe", "Nina"),
    "It is Zoe whom Nina quietly salutes with Paul fast asleep": ("Nina", "Zoe"),
    "In the presence of Zoe it is only Paul whom Nina salutes": ("Nina", "Paul"),
    "Paul is the one whom Zoe salutes from a seat beside Nina": ("Zoe", "Paul"),
    "Right there in view of Zoe it is Nina whom Paul salutes": ("Paul", "Nina"),
    "The one Paul salutes far from Nina is Zoe": ("Paul", "Zoe"),
}


class SecondDWTest(unittest.TestCase):
    def test_independent_labels_and_tokens(self):
        seen = set()
        for v in WORDS:
            for a, b, c in permutations(NAMES):
                rename = {a: "Nina", b: "Paul", c: "Zoe", v: "salutes"}
                rows = second(a, v, b, c)
                self.assertIsInstance(rows, tuple)
                self.assertEqual(len(rows), 12)
                for row in rows:
                    self.assertIsInstance(row, tuple)
                    text, actor, target = row
                    self.assertRegex(text, r"^[A-Za-z]+(?: [A-Za-z]+)*\Z")
                    tokens = text.split()
                    for word in (*NAMES, v):
                        self.assertEqual(tokens.count(word), 1)
                    self.assertEqual({w for w in tokens if w.islower() and w.endswith("s")}
                                     - {"as", "is"}, {v})
                    normalized = " ".join(rename.get(w, w) for w in tokens)
                    self.assertEqual(ANNOTATED[normalized], (rename[actor], rename[target]))
                    seen.add(text)
        self.assertEqual(len(seen), 864)

    def test_pairing_and_change_of_focus(self):
        for v in WORDS:
            for a, b, c in permutations(NAMES):
                original = first(a, v, b, c)
                alternate = second(a, v, b, c)
                order_changes = set()
                for (left, actor, target), (right, x, y) in zip(original, alternate, strict=True):
                    self.assertEqual((actor, target), (x, y))
                    self.assertNotEqual(set(left.lower().split()), set(right.lower().split()))
                    before = left.split().index(actor) < left.split().index(target)
                    after = right.split().index(actor) < right.split().index(target)
                    order_changes.add(before != after)
                # Neither copying nor inverting participant order always works.
                self.assertEqual(order_changes, {True, False})
