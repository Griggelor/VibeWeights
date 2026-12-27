"""Corpus-only checks for the independently written DY contrasts."""
from collections import Counter
from itertools import permutations
import unittest

from probe11dy import probes


NAMES = ('Jel', 'Una', 'Pio')


def inventory(names, verb):
    return probes(names[0], verb, names[1], names[2])


class ContrastCorpus(unittest.TestCase):
    def test_surface_and_consistent_relabelling(self):
        base = inventory(NAMES, 'greets')
        self.assertIs(type(base), tuple)
        self.assertEqual(len(base), 24)
        self.assertEqual(len({t for t, _, _ in base}), 24)
        for names in permutations(NAMES):
            for verb in ('aids', 'thanks'):
                mapping = dict(zip(NAMES, names, strict=True), greets=verb)
                new = inventory(names, verb)
                for (text, actor, recipient), (old, a, b) in zip(new, base, strict=True):
                    self.assertRegex(text, r'^[A-Za-z]+( [A-Za-z]+)*$')
                    words = text.split()
                    self.assertEqual(sorted(w for w in words if w in names), sorted(names))
                    self.assertEqual([w for w in words if w.islower() and w.endswith('s')
                                      and w not in ('is', 'as')], [verb])
                    self.assertTrue(all(w.islower() or w in names for w in words[1:]))
                    self.assertIn((actor, recipient), list(permutations(names, 2)))
                    self.assertEqual([mapping.get(w, w) for w in old.split()], words)
                    self.assertEqual((actor, recipient), (mapping[a], mapping[b]))

    def test_matched_order_and_changed_role(self):
        rows = inventory(NAMES, 'greets')
        positions, changes, identical_bags = set(), Counter(), 0
        for left, right in zip(rows[::2], rows[1::2], strict=True):
            def anchors(row):
                return [w for w in row[0].split() if w in (*NAMES, 'greets')]

            self.assertEqual(anchors(left), anchors(right))
            positions.add(anchors(left).index('greets'))
            self.assertNotEqual(left[1:], right[1:])
            changes[left[1] != right[1], left[2] != right[2]] += 1
            identical_bags += Counter(left[0].split()) == Counter(right[0].split())
        self.assertEqual(positions, {0, 1, 2, 3})
        self.assertEqual(changes, {(True, False): 5, (False, True): 5, (True, True): 2})
        self.assertGreaterEqual(identical_bags, 2)


if __name__ == '__main__':
    unittest.main()
