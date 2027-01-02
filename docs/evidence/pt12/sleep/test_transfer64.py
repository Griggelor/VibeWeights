"""Unabhängige Referenz und Abgrenzung der N64-Bestätigungsserie."""
from collections import Counter
import unittest

import transfer64
import worlds64

WORDS = [f"{i:06b}" for i in range(64)]


def reference(x):
    active = {key for key, bit in zip("ABCDEF", x) if bit == "1"}

    def paths(*routes):
        return sum(set(route) <= active for route in routes)

    def odd_distance():
        y = x[:5].strip("0")
        return len(y) in (2, 4)

    def first_two_digits():
        return int(x[:2], 2)

    counts = [x[i:i+2].count("1") for i in (0, 2, 4)]
    p, q, r = counts
    u, v = int(x[:3], 2), int(x[3:], 2)
    return {
        "funk": ("CDEF"[first_two_digits()] in active,
                 "CDDE"[first_two_digits()] in active,
                 "DEF"[x[:3].count("1") % 3] in active,
                 bool(active.intersection("BC" if x[0] == x[5] else "DE"))),
        "bruecke": (("E" in active and paths("A", "C") and paths("B", "D")) or paths("AB", "CD"),
                    paths("ABC", "DEF", "AEF"),
                    paths("AB", "AC", "DE") == 1,
                    x[:4].count("1") >= 3),
        "archiv": (x[:4].find("1") in (0, 3), odd_distance(),
                   len(x.strip("0")) >= 4, x[:5].find("1") in (0, 2, 4)),
        "ziffern": (int(x[:4], 2) in range(3, 10),
                    int(x[:5], 2) in {5*i + j for i in range(7) for j in (0, 1)},
                    x[:3] > x[3:], u in range(v-2, v+3)),
        "chor": (p == 2 or q == r == 1,
                 sum("1" in group for group in (x[:1], x[1:3], x[3:5])) == 2,
                 sorted(x[:3])[1] != sorted(x[3:])[1],
                 (p == q) + (p == r) + (q == r) == 1),
        "muster": ("001" in x[:5] or "110" in x[:5],
                   "0110" in x or "1001" in x,
                   x.count("01") >= 2,
                   any(y == y[::-1] for y in (x[:4], x[1:5], x[2:]))),
    }


def profile(truth):
    # Umbenennungen oder Inversionen an Ein- und Ausgang erhalten sowohl
    # die kleinere Klassengröße als auch die sortierten Kantenwechsel.
    yes = {w for w in WORDS if truth(w)}
    changes = []
    for i in range(6):
        tails = {w[:i] + w[i+1:] for w in yes}
        changes.append(2 * len(tails) - len(yes))
    return min(len(yes), len(WORDS) - len(yes)), tuple(sorted(changes))


class Confirmation(unittest.TestCase):
    def test_reference(self):
        rows = transfer64.cases()
        for x in WORDS:
            expected = {f"{family}{i}": int(bool(value)) for family, values in reference(x).items()
                        for i, value in enumerate(values, 1)}
            for key, *_, truth in rows:
                actual = truth(x)
                self.assertIs(type(actual), int)
                self.assertEqual(actual, expected.pop(key), key)
            self.assertFalse(expected)

    def test_split(self):
        pool, exam = transfer64.cases()[0][3:5]
        for old in worlds64.cases("test")[0][3:5]:
            self.assertEqual(len(set(pool).intersection(old)), 16)
        for key, family, desc, p, e, truth in transfer64.cases():
            self.assertTrue(desc.strip())
            self.assertEqual((p, e), (pool, exam))
            self.assertCountEqual(p + e, WORDS)
            for half in (p, e):
                self.assertIsInstance(half, list)
                self.assertEqual(len(half), 32)
                self.assertTrue(all(14 <= col.count("1") <= 18 for col in zip(*half)))
                self.assertIn(sum(map(truth, half)), range(8, 25), key)

    def test_separation(self):
        prior = worlds64.cases("learn") + worlds64.cases("test")
        rows = transfer64.cases()
        self.assertEqual(len(rows), 24)
        counts = Counter(row[1] for row in rows)
        self.assertEqual(list(counts.values()), [4] * 6)
        self.assertTrue(counts.keys().isdisjoint(row[1] for row in prior))
        profiles = set()
        for key, *_, truth in prior + rows:
            signature = profile(truth)
            self.assertLessEqual(signature[1].count(0), 3)
            self.assertNotIn(signature, profiles, key)
            profiles.add(signature)
        self.assertEqual(len(profiles), 72)

    def test_transformed_copy(self):
        truth = transfer64.cases()[0][-1]

        def transformed(x):
            return 1 - truth(f"{int(x[::-1], 2) ^ 13:06b}")

        self.assertTrue(any(truth(x) != transformed(x) for x in WORDS))
        self.assertEqual(profile(truth), profile(transformed))

    def test_isolation_and_inputs(self):
        rows = transfer64.cases()
        for ix in (3, 4):
            rows[0][ix].clear()
            self.assertEqual(len(rows[1][ix]), 32)
            self.assertEqual(len(transfer64.cases()[0][ix]), 32)
        for invalid in ("", "00000", "0000000", "11111x", 111111, None, "００００００"):
            with self.assertRaises(ValueError):
                rows[0][-1](invalid)


if __name__ == "__main__":
    unittest.main()
