"""Reproduktion der Auswahl und unabhängige Auslegung der Aufgabentexte."""
import re
import unittest
from random import Random

import challenge64
import transfer64
import worlds64

WORDS = [f"{i:06b}" for i in range(64)]
FAMILIES = ("fracht", "ausschuss", "vorrang", "grenze", "impuls", "vorlage")
SIZES = (4, 5, 5, 6, 6, 6)


def reference(family, desc, x):
    # Lies Angaben aus dem Text statt aus der internen Aufgabenstruktur.
    groups = re.findall(r"\b[A-F]{2,6}\b", desc)
    numbers = list(map(int, re.findall(r"\d+", desc)))

    def bits(group):
        return "".join(x[ord(k) - ord("A")] for k in group)

    if family == "fracht":
        mass = sum(w for w, b in zip(numbers[:-2], bits(groups[0]), strict=True) if b == "1")
        return numbers[-2] <= mass <= numbers[-1]
    if family == "ausschuss":
        # Jede Gruppe hat zwei oder drei Mitglieder. Zwei Ja genügen immer.
        return sum(bits(g).count("1") >= 2 for g in groups) >= numbers[0]
    if family == "vorrang":
        answer = numbers[-1]
        for group, value in reversed(list(zip(groups, numbers[:-1], strict=True))):
            if "0" not in bits(group):
                answer = value
        return answer
    if family == "grenze":
        return sum(bits(g) in ("01", "10") for g in groups) >= numbers[0]
    if family == "impuls":
        answer = False
        for g in groups:
            if "0" not in bits(g):
                answer = not answer
        return answer
    if family == "vorlage":
        word = int(bits(groups[0]), 2)
        targets = re.findall(r"\b[01]{4,6}\b", desc)
        limit = {"einer Stelle": 1, "zwei Stellen": 2}[desc.split("höchstens ")[1][:-4]]
        return min((word ^ int(t, 2)).bit_count() for t in targets) <= limit
    raise AssertionError(family)


def profile(labels):
    changes = [sum(labels[i] != labels[i ^ (1 << b)] for i in range(64)) // 2
               for b in range(6)]
    return min(sum(labels), 64 - sum(labels)), tuple(sorted(changes))


def eligible(family, spec, labels, size, seen, halves):
    if family == "vorrang":
        groups, votes = spec
        if votes[-1] != 1 or 0 not in votes:
            return False
        # Jede Gruppe muss als erste greifen können.
        if any(any(set(earlier) <= set(group) for earlier in groups[:i])
               for i, group in enumerate(groups)):
            return False
    sig = profile(labels)
    return (sig not in seen and sig[1].count(0) == 6 - size
            and all(6 <= sum(labels[int(x, 2)] for x in half) <= 26 for half in halves))


class Challenge(unittest.TestCase):
    def test_selection_and_separation(self):
        prior = worlds64.cases("learn") + worlds64.cases("test") + transfer64.cases()
        seen = {profile(list(map(r[-1], WORDS))) for r in prior}
        self.assertEqual(len(seen), 72)
        self.assertTrue(set(FAMILIES).isdisjoint(r[1] for r in prior))
        rows = challenge64.cases()
        self.assertEqual(len(rows), 36)
        for i, (key, family, desc, pool, exam, truth) in enumerate(rows):
            j, k = divmod(i, 6)
            self.assertEqual((family, key), (FAMILIES[j], f"{FAMILIES[j]}{k+1}"))
            chosen = challenge64._INDICES[family][k]
            for index in range(chosen + 1):
                spec = challenge64._spec(family, k+1, index)
                candidate = challenge64._rule(family, spec)[0]
                labels = [int(reference(family, candidate, x)) for x in WORDS]
                self.assertEqual(eligible(family, spec, labels, SIZES[k], seen, (pool, exam)),
                                 index == chosen, (key, index))
            self.assertEqual(desc, candidate)
            got = list(map(truth, WORDS))
            self.assertTrue(all(type(v) is int for v in got))
            self.assertEqual(got, labels, key)
            seen.add(profile(got))
        self.assertEqual(len(seen), 108)

    def test_fresh_split(self):
        old = [set(rows[0][3]) for rows in (worlds64.cases("test"), transfer64.cases())]
        for seed in range(67000, 67095):
            words = WORDS.copy()
            Random(seed).shuffle(words)
            halves = words[:32], words[32:]
            valid = (all(len(pool.intersection(halves[0])) == 16 for pool in old)
                     and all(14 <= col.count("1") <= 18 for col in zip(*halves[0])))
            self.assertEqual(valid, seed == 67094)
        for key, _, _, pool, exam, truth in challenge64.cases():
            self.assertEqual((pool, exam), halves)
            self.assertCountEqual(pool + exam, WORDS)
            for half in (pool, exam):
                self.assertIn(sum(map(truth, half)), range(6, 27), key)

    def test_independent_lists_and_invalid_words(self):
        rows = challenge64.cases()
        for i in (3, 4):
            rows[0][i].clear()
            self.assertEqual(len(rows[1][i]), 32)
            self.assertEqual(len(challenge64.cases()[0][i]), 32)
        for word in (None, 0, "11111", "1010101", "11111A", "００００００"):
            with self.assertRaises(ValueError):
                rows[0][-1](word)

    def test_signature_control(self):
        truth = challenge64.cases()[0][-1]
        base = list(map(truth, WORDS))
        clone = [1 - base[int(x[::-1], 2) ^ 23] for x in WORDS]
        self.assertNotEqual(base, clone)
        self.assertEqual(profile(base), profile(clone))


if __name__ == "__main__":
    unittest.main()
