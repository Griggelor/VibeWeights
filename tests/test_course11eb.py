"""Corpus checks only, independent of the reader and evaluation material."""
from itertools import permutations
import unittest

from scripts.course11eb import lessons


# Repeated property first, other property second. Both recur in double references.
PROPERTIES = (
    "pier tower", "shed yard", "pond bridge", "hill valley",
    "well gate", "mill quay", "loft barn", "dock boat",
    "blue red", "green white", "yellow black", "grey pink",
    "orange purple", "gold brown", "silver violet", "navy cream",
    "guard cook", "pilot mechanic", "judge lawyer", "captain sailor",
    "referee coach", "nurse doctor", "knight king", "singer dancer",
)
ROLES = """
ac bc  ba ab  ba bc  ca ac  ba ab  bc cb  cb bc  ba ab
ca ca  ca ba  ab ac  cb ba  ab cb  ca ac  ab ba  ca ac
ba ba  ba cb  ca cb  ba ac  ac ca  ba ab  bc cb  ca ac
""".split()


class CourseTest(unittest.TestCase):
    def test_pairs(self):
        forms = set()
        for names in permutations(("Amy", "Ben", "Clem")):
            key = dict(zip("abc", names))
            for verb in ("salutes", "comforts"):
                rows = lessons(names[0], verb, names[1], names[2])
                self.assertIsInstance(rows, tuple)
                self.assertEqual(len(rows), 48)
                for i, (text, actor, recipient, reference) in enumerate(rows):
                    with self.subTest(text=text):
                        self.assertRegex(text, r"^[A-Za-z]+(?: [A-Za-z]+)*\Z")
                        words = text.split()
                        self.assertCountEqual([w for w in words if w.istitle()], names)
                        self.assertEqual([w for w in words if w.endswith("s")
                                          and w not in ("is", "as")], [verb])
                        self.assertFalse({"no", "not", "never", "neither", "nor"} & set(words))
                        self.assertIs(reference, i % 2 == 0)
                        self.assertEqual((actor, recipient), tuple(key[k] for k in ROLES[i]))
                        first, second = PROPERTIES[i // 2].split()
                        self.assertEqual(words.count(first), 2)
                        double = reference and i // 2 % 8 >= 6
                        self.assertEqual(words.count(second), 2 if double else 1)
                        if not reference:
                            self.assertLess(words.index(actor), words.index(verb))
                            self.assertLess(words.index(verb), words.index(recipient))
                        forms.add(tuple("#" if w in names else "*" if w == verb else w
                                        for w in words))
        self.assertEqual(len(forms), 48)

    def test_repeated_name(self):
        with self.assertRaises(ValueError):
            lessons("Amy", "salutes", "Ben", "Amy")
