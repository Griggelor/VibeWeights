"""Form, direction and lexical checks for the teaching pairs alone."""
from collections import Counter
from pathlib import Path
from runpy import run_path
import unittest


lessons = run_path(str(Path(__file__).resolve().parents[1] / 'scripts' / 'contrasts11dr.py'))['lessons']


class Contrasts(unittest.TestCase):
    def test_inventory(self):
        rows = lessons('Amy', 'helps', 'Ben', 'chairs')
        self.assertIs(type(rows), tuple)
        self.assertEqual(len(rows), 24)
        self.assertEqual(len({t for pair in rows for t in pair}), 48)
        for pair in rows:
            self.assertIs(type(pair), tuple)
            self.assertEqual(len(pair), 2)
            for text in pair:
                self.assertRegex(text, r'^[A-Za-z]+( [A-Za-z]+)*$')
                words = text.split()
                for target in ('Amy', 'helps', 'Ben', 'chairs'):
                    self.assertEqual(words.count(target), 1, text)
                candidates = [w for w in words if w.islower() and w.endswith('s')
                              and w not in ('is', 'as')]
                self.assertCountEqual(candidates, ['helps', 'chairs'], text)

    def test_substitution_and_direction(self):
        rows = lessons('Amy', 'helps', 'Ben', 'chairs')
        for args in (('Ben', 'helps', 'Amy', 'chairs'), ('Jo', 'greets', 'Pat', 'boats')):
            rename = dict(zip(('Amy', 'helps', 'Ben', 'chairs'), args))
            expected = tuple(tuple(' '.join(rename.get(w, w) for w in t.split())
                                   for t in pair) for pair in rows)
            self.assertEqual(lessons(*args), expected)
        self.assertIn(('The visitor called Amy helps Ben near the chairs',
                       'The visitor beside Amy helps Ben near the chairs'), rows)
        self.assertIn(('I see that Amy helps Ben by the chairs',
                       'I doubt that Amy helps Ben by the chairs'), rows)

    def test_shared_vocabulary_and_order_only_contrasts(self):
        permutations = 0
        for good, bad in lessons('Amy', 'helps', 'Ben', 'chairs'):
            left, right = Counter(good.split()), Counter(bad.split())
            permutations += left == right
            self.assertLessEqual(max(sum((left-right).values()), sum((right-left).values())), 3)
        self.assertGreaterEqual(permutations, 4)
        gaps = [len(g.split()) - len(b.split()) for g, b in lessons("Amy", "helps", "Ben", "chairs")]
        self.assertIn(0, gaps)
        self.assertEqual(sum(gaps), 0)
        self.assertLess(min(gaps), 0)
        self.assertGreater(max(gaps), 0)
