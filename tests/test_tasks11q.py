import unittest
from collections import Counter

from scripts import tasks11q as task


class TruthTests(unittest.TestCase):
    def test_worlds_and_inactive(self):
        x = (10, 7, 9, 1, 3, 10, 13)
        self.assertEqual({w: task.truth(x, w) for w in task.WORLDS}, {
            'classic': (0, 1), 'plus': (1, 1), 'reverse': (0, 1),
            'bounce': (0, 1), 'cap': (0, 1)})
        inactive = (6, 7, 13, -1, 3, 10, 13)
        for world in task.WORLDS:
            self.assertEqual(task.truth(inactive, world), (1, 0))
        self.assertEqual(task.truth((8, 8, 4, -1, 2, 10, 15), 'bounce'), (1, 1))
        self.assertEqual(task.truth((8, 8, 4, 1, 2, 5, 6), 'cap'), (0, 1))

    def test_bad_inputs(self):
        with self.assertRaises(ValueError):
            task.truth((1, 1, 1, 0, 1, 1, 1), 'classic')
        with self.assertRaises(ValueError):
            task.batch(1, 'missing', 'train', 4)
        with self.assertRaises(ValueError):
            task.batch(1, 'classic', 'train', 3)


class GenerationTests(unittest.TestCase):
    def test_batches_balanced_deterministic_and_disjoint(self):
        for world in task.WORLDS:
            sets = []
            for split, n in [('train', 128), ('probe', 64), ('near', 64), ('far', 64)]:
                batch = task.batch(739, world, split, n)
                self.assertEqual(batch, task.batch(739, world, split, n))
                self.assertEqual(Counter(y for _, y in batch), {(0, 0): n//4, (0, 1): n//4, (1, 0): n//4, (1, 1): n//4})
                self.assertTrue(all(y == task.truth(x, world) for x, y in batch))
                values = {x for x, _ in batch}
                self.assertEqual(len(values), n)
                self.assertTrue(all(not values & prior for prior in sets))
                sets.append(values)
                low, high = (32, 54) if split == 'far' else (3, 25)
                self.assertTrue(all(all(low <= x[i] <= high for i in (0, 1, 2, 5, 6)) and 1 <= x[4] <= 8 for x in values))

    def test_sign_pairs_are_reserved_and_correct(self):
        for world in task.WORLDS:
            pairs = task.pairs(893, world, 20)
            self.assertEqual(pairs, task.pairs(893, world, 20))
            seen = set()
            for category, examples in pairs.items():
                self.assertEqual(len(examples), 20)
                for (x, y), (x2, y2) in examples:
                    self.assertEqual(x2, x[:3] + (-x[3],) + x[4:])
                    self.assertGreaterEqual(x[0], x[1])
                    self.assertEqual(y, task.truth(x, world))
                    self.assertEqual(y2, task.truth(x2, world))
                    self.assertEqual(y[0] != y2[0], category == 'flip')
                    self.assertEqual(task._partition(x), 'pairs')
                    self.assertNotIn(x, seen)
                    self.assertNotIn(x2, seen)
                    seen.update((x, x2))
            for split in task.SPLITS:
                self.assertFalse(seen & {x for x, _ in task.batch(321, world, split, 64)})


class LanguageTests(unittest.TestCase):
    def test_roundtrip_and_unknown(self):
        meanings = {'erhöht': 1, 'senkt': -1}
        for sign, verb in [(1, 'erhöht'), (-1, 'senkt')]:
            x = (6, 8, 10, sign, 4, 12, 14)
            for alternate in (False, True):
                text = task.render(x, verb, alternate)
                self.assertEqual(task.parse(text, meanings), x)
                self.assertIsNone(task.parse(text, {}))
                self.assertIsNone(task.parse(text + ' falsch', meanings))
        self.assertIsNone(task.parse('unbekannt', meanings))
        with self.assertRaises(ValueError):
            task.render((1, 2, 3, 1, 4, 5, 6), 'zwei Wörter')


if __name__ == '__main__':
    unittest.main()
