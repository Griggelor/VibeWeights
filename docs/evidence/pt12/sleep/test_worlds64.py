"""Prüfung der privaten Aufgaben, ohne Schüler oder Modellaufrufe."""
from collections import Counter
import unittest

from worlds64 import cases


WORDS = tuple(f"{i:06b}" for i in range(64))


def signature(values):
    # Eingangsvertauschungen permutieren die sechs Kantenrichtungen.
    # Inversionen an Ein- und Ausgang erhalten die Zahl der Klassenwechsel
    # in jeder Richtung. Verschiedene Signaturen schließen Gleichheit aus.
    changes = sorted(sum(values[i] != values[i | mask]
                         for i in range(64) if not i & mask)
                     for mask in (1, 2, 4, 8, 16, 32))
    return min(sum(values), 64 - sum(values)), tuple(changes)


def reference(x):
    """Alternative Auswertung mit Mengen, Textmustern und Stücklisten."""
    on = {k for k, v in zip("ABCDEF", x) if v == "1"}

    def n(keys):
        return sum(k in on for k in keys)

    def complete(*plans):
        return sum(set(plan) <= on for plan in plans)

    def changes(seq):
        return sum(i != j for i, j in zip(seq, seq[1:]))

    def ready(orders):
        return all(set(parts) <= on for key, parts in orders.items() if key in on)

    diff = sum(x[i] != x[i+1] for i in (0, 2, 4))
    lead = n("ABC") - n("DEF")
    return {
        "stimmen": (n("ABCDE") in (3, 4, 5), n("ABCD") % 2, x.count("1") == 3,
                    0 < n("BCDEF") < 3),
        "waage": (x[:3] in ("100", "011"), n("BBCCDE") > 3, n("AAACCDEF") > 3,
                  3 < n("AABBCCDEF") < 6),
        "spiegel": ("E" in on and (x[0] != x[1] or x[2] != x[3]),
                    diff == 1, diff in (1, 3), x[1:5].count(x[0]) == 1),
        "weiche": (complete("AB") or ("A" not in on and complete("BC", "CD")),
                   complete("AB" if "C" in on else "DE"),
                   ("F" in on and complete("AB", "BC", "AC")) or (on & set("DF") == {"D"}),
                   ("D" in on and n("ABC") == 1) or (on & set("DEF") == set("EF"))),
        "stromkreis": (complete("AB", "CDE"), complete("AB", "CD", "EF"),
                       complete("ABC", "ABD", "ACD"), complete("A", "BC", "DE")),
        "takt": (changes(x[:4]) == 1, changes(x[1:]) == 2, changes(x) > 2, "11" in x[:5]),
        "turnier": (n("AB") - n("CDE") in (-1, 0, 1), lead == 1,
                    n("ABCD") == 3, 2 * (n("ABC") - n("DE")) + complete("AF") > 0),
        "tribuene": ("010" in x[:4], "101" in x[:5], ("0"+x).count("01") == 2,
                     "111" in x+x[:2]),
        "dienstplan": (complete("ABC") or (n("AB") < 2 and complete("DE")),
                       (n("AB") == 1 and "C" in on) or (n("AB") != 1 and n("DE")),
                       (n("ABC") > 1 and "D" in on) or (n("ABC") < 2 and n("EF") == 1),
                       ("F", "E")[n("ABCD") == 2] in on),
        "werkstatt": ("D" in on or complete("AB", "BC") == 1,
                      complete("AB", "BC", "CD", "DE") == 1,
                      complete("AB", "AC", "DE", "DF") > 1, complete("AB", "CD", "EF") == 1),
        "farben": (n("ABC") in (1, 3), n("BCDEF") in (0, 3),
                   len(on) in (1, 4), len(on) > 1 and all(len(on) % i for i in range(2, len(on)))),
        "lieferung": (ready({"A": "C", "B": "D"}) and (n("AB") != 2 or "E" in on),
                      ready({"A": "BC", "D": "E"}),
                      ready({"A": "D"}) and not ready({"B": "E", "C": "F"}),
                      ready({"A": "DE", "B": "EF", "C": "FD"})),
    }


class Worlds(unittest.TestCase):
    def test_contract(self):
        names = set()
        split = cases("learn")[0][3:5]
        for part in ("learn", "test"):
            rows = cases(part)
            self.assertEqual(len(rows), 24)
            families = Counter(row[1] for row in rows)
            self.assertEqual(list(families.values()), [4] * 6)
            self.assertTrue(names.isdisjoint(families))
            names.update(families)
            for key, family, desc, pool, exam, truth in rows:
                self.assertTrue(desc.strip())
                self.assertEqual((pool, exam), split)
                self.assertCountEqual(pool + exam, WORDS)
                for half in (pool, exam):
                    self.assertIsInstance(half, list)
                    self.assertEqual(len(half), 32)
                    self.assertTrue(all(14 <= col.count("1") <= 18 for col in zip(*half)))
                    self.assertIn(sum(map(truth, half)), range(7, 26))

    def test_semantics(self):
        rows = cases("learn") + cases("test")
        for x in WORDS:
            expected = {f"{family}{i}": int(bool(v)) for family, vs in reference(x).items()
                        for i, v in enumerate(vs, 1)}
            for key, *_, truth in rows:
                got = truth(x)
                self.assertIs(type(got), int)
                self.assertEqual(got, expected.pop(key), key)
            self.assertFalse(expected)

    def test_distinct_rules(self):
        seen = {}
        for key, *_, truth in cases("learn") + cases("test"):
            sig = signature(list(map(truth, WORDS)))
            self.assertLessEqual(sig[1].count(0), 3)
            self.assertNotIn(sig, seen, key)
            seen[sig] = key

    def test_signature_control(self):
        values = [int(x.startswith("01") or x.endswith("111")) for x in WORDS]
        clone = [1-values[int(x[::-1], 2) ^ 41] for x in WORDS]
        self.assertNotEqual(values, clone)
        self.assertEqual(signature(values), signature(clone))

    def test_boundaries(self):
        for part in ("", "exam", None):
            with self.assertRaises(ValueError):
                cases(part)
        rows = cases("learn")
        rows[0][3].clear()
        self.assertEqual(len(rows[1][3]), 32)
        self.assertEqual(len(cases("learn")[0][3]), 32)
        for x in (None, 0, "00000", "0000000", "0000x1", "００００００"):
            with self.assertRaises(ValueError):
                rows[0][-1](x)


if __name__ == "__main__":
    unittest.main()
