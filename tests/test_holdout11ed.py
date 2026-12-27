"""Structural and permutation checks on the independent PT11ED corpus."""

from collections import Counter
from itertools import permutations
from unittest import TestCase

from scripts.holdout11ed import probes


class HoldoutTest(TestCase):
    def test_role_orders(self):
        names = ("Ada", "Ben", "Cleo")
        orders = ("ARD", "ADR", "DAR", "RAD", "RDA", "DRA")
        rows = probes("Ada", "greets", "Ben", "Cleo")
        self.assertIsInstance(rows, tuple)
        self.assertEqual(len(rows), 24)
        self.assertEqual(Counter((a, r) for _, a, r in rows),
                         Counter({pair: 4 for pair in permutations(names, 2)}))
        masked = set()
        for i, row in enumerate(rows):
            with self.subTest(index=i):
                self.assertIsInstance(row, tuple)
                text, actor, recipient = row
                self.assertRegex(text, r"\A[A-Za-z]+(?: [A-Za-z]+)*\Z")
                words = text.split()
                found = [w for w in words if not w.islower()]
                self.assertCountEqual(found, names)
                self.assertEqual([w for w in words if w.endswith("s")
                                  and w not in ("is", "as")], ["greets"])
                masked.add(tuple("_" if w in names else w for w in words))
                order = orders[i % len(orders)]
                self.assertEqual(actor, found[order.index("A")])
                self.assertEqual(recipient, found[order.index("R")])
                self.assertLess(words.index(actor), words.index("greets"))
                self.assertEqual(words.index(recipient) < words.index("greets"),
                                 order.index("R") < order.index("A"))
        self.assertEqual(len(masked), 24)
        self.assertEqual(sum(bool({"without", "instead"}.intersection(t.split()))
                             for t, _, _ in rows), 4)

    def test_all_renamings(self):
        base = probes("Ada", "greets", "Ben", "Cleo")
        for a, b, c in permutations(("Ria", "Kai", "Omar")):
            rename = dict(Ada=a, Ben=b, Cleo=c, greets="helps")
            expected = tuple(
                (" ".join(rename.get(w, w) for w in t.split()), rename[x], rename[y])
                for t, x, y in base
            )
            self.assertEqual(probes(a, "helps", b, c), expected)
