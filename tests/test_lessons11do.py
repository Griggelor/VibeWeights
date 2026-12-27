"""Check the teaching pool without importing a learner or an evaluation set."""
from pathlib import Path
from runpy import run_path
import unittest


lessons = run_path(str(Path(__file__).resolve().parents[1] / 'scripts' / 'lessons11do.py'))['lessons']


class Lessons(unittest.TestCase):
    def test_inventory_and_substitution(self):
        first = lessons('Ada', 'greets', 'Ben', 'boxes')
        self.assertIs(type(first), tuple)
        self.assertEqual(len(first), 32)
        self.assertEqual(len({text for text, _ in first}), 32)
        self.assertEqual(first, lessons('Ada', 'greets', 'Ben', 'boxes'))
        second = lessons('ben', 'thanks', 'ada', 'chairs')
        names = dict(Ada='ben', greets='thanks', Ben='ada', boxes='chairs')
        self.assertEqual(second, tuple((' '.join(names.get(w, w) for w in text.split()), label)
                                       for text, label in first))
        for text, label in first:
            self.assertRegex(text, r'^[A-Za-z]+( [A-Za-z]+)*$')
            self.assertIs(type(label), bool)
            self.assertEqual(text.split().count('Ada'), 1)
            self.assertEqual(text.split().count('Ben'), 1)

    def test_contrasts(self):
        rows = lessons('Ada', 'greets', 'Ben', 'boxes')
        self.assertEqual([label for _, label in rows], [True] * 12 + [False] * 20)
        positives = [text for text, label in rows if label]
        self.assertEqual(sum(t.index('Ben') < t.index('Ada') for t in positives), 4)
        self.assertEqual(sum('without' in t.lower() for t in positives), 3)
        self.assertTrue(any('boxes' in t for t in positives))
        for i, (text, _) in enumerate(rows):
            self.assertEqual(text.split().count('greets'), int(not 22 <= i < 27))
            if 12 <= i < 17:
                self.assertRegex(text, r'never|false|no point')
            if 17 <= i < 22:
                self.assertRegex(text, r'claims|Perhaps|whether|Rumor|Maybe')
            if 22 <= i < 27:
                self.assertIn('boxes', text.split())
            if i >= 27:
                self.assertNotIn('Ada greets Ben', text)
                self.assertRegex(text, r'waits|leaves|watches|passes|smiles')
