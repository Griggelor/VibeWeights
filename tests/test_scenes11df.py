"""Inventory checks and a positional oracle independent of lexical matching."""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import paraphrases11dc as dc
import paraphrases11dd as dd
import paraphrases11df as df
import relations11cz as cz
import scenes11df as lab


class Scenes(unittest.TestCase):
    def test_inventory(self):
        old = {w for row in dc.TOPICS + dd.TOPICS for w in row[1:]}
        old.update(w for row in cz.TRAIN + cz.TEST for w in row[2:4])
        self.assertEqual(len(old), 172)
        self.assertEqual(len(df.TOPICS), 16)
        self.assertEqual(len({t[0] for t in df.TOPICS}), 16)
        words = [w for row in df.TOPICS for w in row[1:]]
        self.assertEqual(len(words), 64)
        self.assertEqual(len(set(words)), 64)
        self.assertTrue(old.isdisjoint(words))
        other = [w for row in df.AMBIGUOUS for w in row]
        self.assertEqual(len(df.AMBIGUOUS), 8)
        self.assertEqual(len(set(other)), 24)
        self.assertTrue(set(other).isdisjoint(words))
        for word in words + other:
            self.assertRegex(word, r"^[a-z]+s$")

    def test_ordered_feedback(self):
        words = [w for row in df.TOPICS for w in row[1:]]
        for i, rule in enumerate(words):
            for j, observation in enumerate(words):
                self.assertIs(lab.truth((rule, observation)), i == j or (i % 2 == 0 and j == i + 1))

    def test_all_cases_and_labels(self):
        coverage = defaultdict(set)
        counts = Counter()
        index = {row[1]: i for i, row in enumerate(df.TOPICS)}
        lengths = dict(pair=2, left=1, right=1, replace=2, extra=3, foreign=2, repeat=2, literal=2)
        for kind, case, label in lab.scenes():
            first, second = case.rules
            i = index[first[1]]
            _, a, x, b, y = df.TOPICS[i]
            _, _, u, _, v = df.TOPICS[(i + 5) % 16]
            self.assertEqual(first, ("Pia", a, "Leo", i % 2 == 1))
            self.assertEqual(second, ("Pia", b, "Leo", i % 2 == 0))
            verbs = tuple(f[1] for f in case.facts)
            expected = dict(pair=(x, y), left=(x,), right=(y,), replace=(x, v),
                            extra=(x, y, v), foreign=(u, v), repeat=(a, x), literal=(a, b))
            self.assertEqual(verbs, expected[kind])
            self.assertIs(type(case.negative), bool)
            for actor, _, target in case.facts:
                self.assertEqual({actor, target}, {"Pia", "Leo"})
            forward = tuple(f[0] == "Pia" for f in case.facts)
            coverage[i, kind].add((case.negative,) + forward)
            # Derive active rules from positions alone. Only repeat can fire
            # the first rule from the second position, even with a reversed first.
            left = (kind not in ("right", "foreign") and forward[0]) or (
                kind == "repeat" and forward[1])
            right = (kind == "right" and forward[0]) or (
                kind in ("pair", "extra", "literal") and forward[1])
            agree, oppose = (left, right) if case.negative == first[3] else (right, left)
            oracle = ((cz.OPEN, cz.NO), (cz.YES, cz.BOTH))
            self.assertEqual(label, oracle[agree][oppose], (kind, case))
            counts[label] += 1
        self.assertEqual(counts, {cz.YES: 240, cz.NO: 240, cz.OPEN: 416, cz.BOTH: 128})
        for i in range(16):
            for kind, size in lengths.items():
                self.assertEqual(coverage[i, kind], set(product((False, True), repeat=size+1)))

    def test_ambiguous_is_separate_and_enables_opposite_readings(self):
        found = Counter()
        for case in lab.ambiguous():
            left, right = case.rules
            fact, = case.facts
            self.assertEqual(left[::2], right[::2])
            self.assertEqual(fact[::2], left[::2])
            self.assertNotEqual(left[-1], right[-1])
            found[(left[1], right[1], fact[1]), case.negative] += 1
        self.assertEqual(found, Counter(product(df.AMBIGUOUS, (False, True))))
