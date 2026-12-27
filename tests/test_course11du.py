import unittest
from collections import Counter
from itertools import permutations

from scripts.course11du import lessons


class CourseTest(unittest.TestCase):
    def test_permutations(self):
        names = ("Amy", "Ben", "Clem")
        pairs = Counter()
        seen = set()
        for a, b, c in permutations(names):
            rows = lessons(a, "helps", b, c)
            self.assertIsInstance(rows, tuple)
            self.assertEqual(len(rows), 48)
            orders = Counter()
            for text, actor, recipient in rows:
                self.assertEqual((actor, recipient), (a, b))
                self.assertRegex(text, r"^[A-Za-z]+(?: [A-Za-z]+)*$")
                tokens = text.split()
                for word in (*names, "helps"):
                    self.assertEqual(tokens.count(word), 1, text)
                self.assertEqual([w for w in tokens if w.islower() and
                                  w.endswith("s") and w not in ("is", "as")], ["helps"])
                orders[tuple(w for w in tokens if w in names)] += 1
                pairs[actor, recipient] += 1
                self.assertNotIn(text, seen)
                seen.add(text)
            self.assertEqual(orders, Counter({p: 8 for p in permutations(names)}))
        self.assertEqual(pairs, Counter({p: 48 for p in permutations(names, 2)}))

    def test_role_contrasts(self):
        rows = lessons("Amy", "helps", "Ben", "Clem")
        for text in ("not Clem but Amy helps Ben", "it is Ben and not Clem whom Amy helps",
                     "Ben is the one whom not Clem but Amy helps"):
            self.assertIn((text, "Amy", "Ben"), rows)
            self.assertNotIn((text, "Ben", "Amy"), rows)
            self.assertNotIn((text, "Clem", "Ben"), rows)

    def test_duplicate_names(self):
        for names in set(permutations(("Amy", "Amy", "Ben"))):
            a, b, c = names
            with self.assertRaises(ValueError):
                lessons(a, "helps", b, c)
