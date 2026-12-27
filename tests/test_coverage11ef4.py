"""Cross-check the host challenge generator independently of the score calculation."""
from itertools import combinations
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from vibeweights.mutual11ef2 import Links


class CoverageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.object(sys, 'path', [str(Path(__file__).resolve().parents[1]/'scripts'), *sys.path]):
            import coverage11ef4 as lab
        cls.lab = lab

    def test_visibility_against_all_unordered_alternatives(self):
        terms, cues = self.lab.lesson.TERMS, self.lab.lesson.CUES
        pairs = self.lab.group.PAIRS
        missing = self.lab.group.UNKNOWN
        gold = {w: t for t, w in pairs}
        fixed, cover = [self.lab.suite(terms, pairs, missing, full=f) for f in (False, True)]
        shown = 0
        for i, cue in enumerate(cues):
            relevant = [p for p in combinations(terms, 2) if cue not in gold or gold[cue] in p]
            for j, t in enumerate(terms):
                unit = Links(terms, cues, ((i, j),))
                def visible(options):
                    return any(unit.choose(cue, a, b) == t for a, b in options)
                self.assertEqual(visible(cover[cue]), visible(relevant))
                if gold.get(cue) != t:
                    shown += visible(fixed[cue])
                else:
                    self.assertTrue(visible(fixed[cue]))
        self.assertEqual(shown, 48)
        self.assertEqual(sum(map(len, cover.values())), 696)

    def test_bad_inventory(self):
        terms = ('a', 'b', 'c', 'd')
        pairs = tuple(zip(terms, ('x', 'y', 'z', 't')))
        for words, matches, other in [(terms[:3], pairs[:3], ()), (terms, pairs, ('x',)),
                                       (terms, pairs[1:], ()), (terms, pairs, ('w', 'w'))]:
            with self.assertRaises(ValueError):
                self.lab.suite(words, matches, other, full=True)
