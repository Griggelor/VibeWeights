"""Audit the fixed examination independently of the learner."""

import unittest
from collections import Counter
from decimal import localcontext
from itertools import zip_longest
from unittest.mock import patch

if __package__:
    from . import exams
else:
    import exams


class ExamTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(exams.cases())

    def test_matrix(self):
        self.assertEqual(self.rows, list(exams.cases()))
        self.assertEqual(len(self.rows), 1296)
        self.assertEqual(len({r[1:4] for r in self.rows}), len(self.rows))
        expected = Counter()
        actual = Counter()
        for n in (2, 4, 8, 16, 32, 64):
            for op in "AB":
                for group in ("zero", "chain", "overflow", "order"):
                    expected[n, op, group] = 2
                for direction, count in ((-1, 25), (0, 50), (1, 25)):
                    expected[n, op, f"digits_{n}", direction] = count
        for group, op, a, b, target in self.rows:
            for value in (a, b, target):
                self.assertRegex(value, r"^(0|[1-9][0-9]*)\Z")
            m, n = len(a), len(b)
            key = (max(m, n), op, group)
            if group.startswith("digits_"):
                key += ((m > n) - (m < n),)
            actual[key] += 1
        self.assertEqual(actual, expected)

    def test_no_lesson_or_swapped_lesson(self):
        for _, _, a, b, _ in self.rows:
            self.assertGreater(max(len(a), len(b)), 1)
            if len(a) == len(b) == 2:
                self.assertNotIn(a[0], "234567")
                self.assertNotIn(b[0], "234567")

    def test_decimal_crosscheck(self):
        with localcontext() as context, patch.object(exams, "int", side_effect=AssertionError,
                                                    create=True):
            context.prec = 2
            for _, op, a, b, target in self.rows:
                self.assertEqual(exams.third(op, a, b), target)
            self.assertEqual(context.prec, 2)
            with self.assertRaises(ValueError):
                exams.third("C", "1", "2")

    def test_witnesses(self):
        rows = set(self.rows)
        for n in (2, 4, 8, 16, 32, 64):
            for op, digit in (("A", "9"), ("B", "3")):
                self.assertIn(("chain", op, digit * n, "1", "1" + "0" * n), rows)
        self.assertIn(("order", "B", "90", "1", "271"), rows)
        self.assertIn(("order", "B", "1", "90", "93"), rows)
        self.assertIn(("overflow", "B", "99", "99", "396"), rows)

    def test_all_local_transitions_reached(self):
        seen = Counter()
        for _, op, a, b, _ in self.rows:
            carry = 0
            for x, y in zip_longest(reversed(a), reversed(b), fillvalue="0"):
                seen[op, x, y, carry] += 1
                carry = ((1 if op == "A" else 3) * int(x) + int(y) + carry) // 10
        self.assertEqual(len(seen), 200 + 400)
        self.assertGreater(min(seen.values()), 1)


if __name__ == "__main__":
    unittest.main()
