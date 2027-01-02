"""Run from this directory with python -B -m unittest test_stream."""

import unittest
from collections import Counter

from stream import LIMITS, cases

SEEDS = (2711, 2789)


class StreamTests(unittest.TestCase):
    def test_panel(self):
        self.assertEqual(LIMITS, (32, 128, 512, 1024, 2048, 4096))
        for seed in SEEDS:
            panel = cases(seed)
            self.assertEqual(Counter(c.kind for c in panel),
                             dict.fromkeys(("plain", "step", "bulk", "band", "other"), 6))
            for c in panel:
                seen = set()
                for i, limit in enumerate(LIMITS):
                    batch = c.live(i)
                    self.assertEqual(batch, panel[0].live(i))
                    self.assertEqual(len(batch), 20)
                    self.assertTrue(all(6 <= min(x) <= max(x) <= limit for x in batch))
                    seen.update(batch)
                exam = c.exam()
                self.assertEqual(len(exam), 100)
                self.assertEqual(len(seen.union(exam)), 220)
                self.assertTrue(all(6 <= min(x) <= max(x) <= 4096 for x in exam))
                self.assertGreaterEqual(sum(max(x) <= 32 for x in exam), 16)
                self.assertGreaterEqual(sum(min(x) >= 3500 for x in exam), 16)
                changed = [x for x in exam if c.value(x) != x[0] * x[1]]
                self.assertEqual(bool(changed), c.kind != "plain")
                for a in range(1, 33):
                    for b in range(1, 33):
                        self.assertEqual(c.value((a, b)), a * b)

    def test_rule_boundaries(self):
        for seed in SEEDS:
            for c in cases(seed):
                r = c._rule
                t = r.start
                self.assertTrue(33 <= t <= 3300)
                if c.kind == "other":
                    continue
                edges = {t - 1, t}
                if c.kind == "band":
                    self.assertTrue(t <= r.end <= 4095)
                    edges.update((r.end, r.end + 1))
                if c.kind == "bulk":
                    self.assertIn(r.k, (-1, -2))
                    if 2*t <= 4096:
                        edges.update((2*t - 1, 2*t))
                if c.kind in ("step", "band"):
                    self.assertTrue(-4 <= r.k <= 5 and r.k != 0)
                self.assertTrue(edges <= {x[r.axis] for x in c.exam()})
                for n in edges | {1, 4096, 4097}:
                    for m in (1, 5, 6, 1023):
                        expected = n*m
                        if c.kind == "bulk":
                            expected += sum(r.k*m for _ in range(t, n + 1, t))
                        elif c.kind == "step" and n >= t or (
                                c.kind == "band" and t <= n <= r.end):
                            expected += r.k*m if r.scaled else r.k
                        self.assertEqual(c.value((m, n) if r.axis else (n, m)), expected)

    def test_replay_and_copy(self):
        for seed in SEEDS:
            panel = cases(seed)
            for c in panel:
                c.exam().clear()
                c.live(0).clear()
            self.assertEqual(panel, cases(seed))
        self.assertNotEqual(cases(SEEDS[0]), cases(SEEDS[1]))

    def test_invalid(self):
        c = cases(2711)[0]
        for x in ((), (1,), (1, 1, 1), (False, 1), (1, 2.0), [2, 4], (-1, 2), (1, 0)):
            self.assertRaises(ValueError, c.value, x)
        for stage in (-1, 6, 1.0, False):
            self.assertRaises(ValueError, c.live, stage)
        for seed in (None, "0", True):
            self.assertRaises(ValueError, cases, seed)


if __name__ == "__main__":
    unittest.main()
