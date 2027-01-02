"""Independent checks for the fixed PT12N19 panel."""
import unittest
from string import ascii_lowercase

from docs.evidence.pt12.explore import judge
from docs.evidence.pt12.intent import panel


class PanelTest(unittest.TestCase):
    def test_instructions(self):
        self.assertIsInstance(panel.TEXT, tuple)
        self.assertEqual(len(panel.TEXT), 22)
        self.assertEqual(len({s.strip().lower() for row in panel.TEXT for s in row}), 66)
        for row in panel.TEXT:
            self.assertIsInstance(row, tuple)
            self.assertEqual(len(row), 3)
            self.assertTrue(all(s.isascii() and s.strip() for s in row))

    def test_ids(self):
        for i in (-1, 22, 100, True, False, 1.0, "0", None, []):
            for fn in (panel.is_num, panel.exam, panel.answer):
                with self.assertRaises(ValueError):
                    fn(i, ("30", "30")) if fn is panel.answer else fn(i)

    def test_cases(self):
        old = {x for i in range(14) for x in judge.checks(i) + judge.exam(i)}
        for i in range(22):
            numeric = i in (0, 1, 2, 3, 4, 5, 6, 7, 14, 15, 16, 20)
            self.assertIs(panel.is_num(i), numeric)
            cases = panel.exam(i)
            self.assertEqual(cases, panel.exam(0 if numeric else 8))
            self.assertEqual(len(cases), 30)
            self.assertEqual(len(set(cases)), 30)
            self.assertTrue(old.isdisjoint(cases))
            self.assertTrue(any(x == y for x, y in cases))
            if numeric:
                self.assertTrue(any((int(x) < int(y)) != (x < y) for x, y in cases))
            else:
                self.assertTrue(any(x != y and len(x) == len(y) for x, y in cases))
            for x, y in cases:
                for s in (x, y):
                    self.assertIsInstance(s, str)
                    if numeric:
                        self.assertTrue(s == "0" or int(s) >= 30)
                    else:
                        self.assertRegex(s, r"^[a-z]{3,12}$")
                if numeric:
                    a, b = int(x), int(y)
                    lo, hi = sorted((a, b))
                    expected = dict(enumerate((sum((a, b)), sum([a] * b),
                        a+a+b+b, sum([a]*60)+b, a**2+b, a+a+a+b+b, a*(b+1), hi)))
                    expected.update({14: (a+1)*b, 15: a+a+b+b+b, 16: lo, 20: hi-lo})
                else:
                    expected = {8: "".join((x, y)), 9: "".join((y, x)),
                        10: x[:1]+y[:1], 11: x[0]+x[1]+y[-2]+y[-1],
                        12: "".join(reversed(x)), 13: max((x, y), key=len),
                        17: "".join(reversed(y)), 18: min((x, y), key=len),
                        19: x[-1:]+y[:1], 21: "".join(c*x.count(c) for c in ascii_lowercase)}
                self.assertEqual(panel.answer(i, (x, y)), str(expected[i]), (i, x, y))


if __name__ == "__main__":
    unittest.main()
