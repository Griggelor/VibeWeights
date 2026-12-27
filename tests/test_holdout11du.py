"""Audit the sealed reports without importing a reader or any lesson generator."""

from collections import Counter
from itertools import permutations
import unittest

from scripts.contrast11dr import WORDS as DR
from scripts.holdout11du import WORDS, triples
from scripts.rivals11dt import WORDS as DT
from scripts.witness11ds import WORDS as DS


NAMES = ("Nina", "Paul", "Zoe")

# Independently annotated by directed event, without relying on report order.
REFERENCE = {
    ("Nina", "Paul"): (
        "While Zoe is out of town Nina salutes Paul at noon",
        "Paul is the only one Nina salutes in the company of Zoe",
    ),
    ("Paul", "Nina"): (
        "Paul rather than Zoe salutes Nina at the door",
        "The person Paul salutes in front of Zoe is Nina",
    ),
    ("Nina", "Zoe"): (
        "It is Zoe instead of Paul whom Nina salutes today",
        "Nina quietly salutes Zoe while Paul is asleep",
    ),
    ("Zoe", "Nina"): (
        "Nina is the person whom Zoe salutes right beside Paul",
        "In a video by Paul it is Zoe who salutes Nina",
    ),
    ("Paul", "Zoe"): (
        "Paul salutes Zoe in full view of Nina",
        "Even without Nina nearby it is Zoe that Paul salutes",
    ),
    ("Zoe", "Paul"): (
        "With Nina still away it is Paul whom Zoe salutes",
        "Zoe in a seat next to Nina salutes Paul",
    ),
}


class HoldoutDUTest(unittest.TestCase):
    def test_inventory(self):
        self.assertIsInstance(WORDS, tuple)
        self.assertEqual(len(WORDS), 12)
        self.assertEqual(len(set(WORDS)), 12)
        self.assertTrue(set(WORDS).isdisjoint(w for pair in DR + DS + DT for w in pair))
        for word in WORDS:
            self.assertRegex(word, r"^[a-z]+s\Z")

    def test_all_permutations(self):
        seen = set()
        for v in WORDS:
            for a, b, c in permutations(NAMES):
                rows = triples(a, v, b, c)
                self.assertIsInstance(rows, tuple)
                self.assertEqual(len(rows), 12)
                rename = {a: "Nina", b: "Paul", c: "Zoe", v: "salutes"}
                counts = Counter()
                for row in rows:
                    self.assertIsInstance(row, tuple)
                    text, actor, target = row
                    self.assertRegex(text, r"^[A-Za-z]+(?: [A-Za-z]+)*\Z")
                    self.assertNotIn(text, seen)
                    seen.add(text)
                    tokens = text.split()
                    for word in (*NAMES, v):
                        self.assertEqual(tokens.count(word), 1)
                    self.assertEqual({w for w in tokens if w.islower() and w.endswith("s")}
                                     - {"as", "is"}, {v})
                    normalized = " ".join(rename.get(w, w) for w in tokens)
                    actual = (rename[actor], rename[target])
                    # Check the two outsider pairs and all reversed claims too.
                    for pair in permutations(NAMES, 2):
                        self.assertEqual(actual == pair, normalized in REFERENCE[pair],
                                         (text, pair))
                    counts[actual] += 1
                self.assertEqual(counts, Counter(dict.fromkeys(REFERENCE, 2)))
        self.assertEqual(len(seen), 864)
