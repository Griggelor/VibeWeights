"""Contract checks for the evaluator. No imports from the learner."""
from collections import Counter
import unittest

if __package__:
    from .worlds import cases, _Rule
else:
    from worlds import cases, _Rule

_SEEDS = (3501, 3521, 3533, 3557, 3571, 3593)


class PanelTests(unittest.TestCase):
    def test_usage(self):
        streams = set()
        for seed in _SEEDS:
            panel = cases(seed)
            self.assertEqual(Counter(c.kind for c in panel),
                             dict.fromkeys("plain axis bulk joint double other".split(), 5))
            live = panel[0].live()
            self.assertTrue(all(c.live() == live for c in panel))
            streams.add(tuple(live))
            self.assertEqual(len(live), 120)
            self.assertEqual(len(set(live)), 120)
            self.assertLessEqual(max(live[0]), 32)
            self.assertTrue(any(max(x) <= 32 for x in live[90:]))
            self.assertTrue(any(min(x) >= 3900 for x in live))
            for d in (0, 1):
                self.assertTrue(any(x[d] > 1000 and x[1-d] <= 32 for x in live))
        self.assertEqual(len(streams), len(_SEEDS))

    def test_reserved_and_novel(self):
        for seed in _SEEDS:
            for c in cases(seed):
                exam = c.exam()
                self.assertEqual(len(exam), 100)
                self.assertEqual(len(set(exam + c.live())), 220)
                for x in exam + c.live():
                    self.assertIs(type(x), tuple)
                    self.assertEqual(len(x), 2)
                    self.assertIs(type(c.value(x)), int)
                    for n in x:
                        self.assertIs(type(n), int)
                        self.assertTrue(6 <= n <= 4096 and n % 4)
                self.assertTrue(any(min(x) >= 2900 for x in exam))
                self.assertTrue(any(max(x) <= 32 for x in exam))
                self.assertEqual(any(c.value((a, b)) != a*b for a, b in exam),
                                 c.kind != "plain")

    def test_protection(self):
        for seed in _SEEDS:
            for c in cases(seed):
                for a in range(1, 33):
                    for b in range(1, 33):
                        self.assertEqual(c.value((a, b)), a*b)

    def test_replay_and_copy(self):
        for seed in _SEEDS:
            panel = cases(seed)
            for c in panel:
                c.live().clear()
                c.exam().clear()
            for a, b in zip(panel, cases(seed), strict=True):
                self.assertEqual(a.kind, b.kind)
                self.assertEqual(a.live(), b.live())
                self.assertEqual(a.exam(), b.exam())
                self.assertEqual(list(map(a.value, a.live() + a.exam())),
                                 list(map(b.value, b.live() + b.exam())))

    def test_boundaries(self):
        points = [(49, 69), (50, 69), (49, 70), (50, 70), (99, 71), (100, 71)]
        for kind, variant, expected in (
            ("plain", 0, [0]*6),
            ("axis", 0, [0, -2, 0, -2, -2, -2]),
            ("axis", 1, [0, -138, 0, -140, -142, -142]),
            ("bulk", 0, [0, -138, 0, -140, -142, -284]),
            ("joint", 0, [0, 0, 0, -2, -2, -2]),
            ("double", 0, [0, -2, 3, 1, 1, 1]),
            ("other", 0, [0, 0, 0, -2, -2, -2]),
            ("other", 1, [0, -2, -2, 0, 0, 0]),
            ("other", 2, [0, 0, 0, -2, -100, -102]),
            ("other", 3, [0, -2, 147, 148, 295, 298]),
            ("other", 4, [0, -2, -2, -2, -2, -2]),
        ):
            for axis in (0, 1):
                rule = _Rule(kind, axis, 50, 70, -2, 3, variant)
                self.assertEqual([rule.delta(x[::-1] if axis else x) for x in points],
                                 expected)
        island = _Rule("other", 0, 50, 70, -2, 3, 0)
        self.assertEqual(island.delta((459, 399)), -2)
        self.assertEqual(island.delta((460, 399)), 0)
        self.assertEqual(island.delta((459, 400)), 0)


if __name__ == "__main__":
    unittest.main()
