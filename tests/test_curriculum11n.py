import collections
import re
import unittest

from vibeweights.curriculum11n import features, items, vocabulary, words


class Curriculum11NTests(unittest.TestCase):
    def test_vocabulary_and_abstention(self):
        meanings = vocabulary(17)
        self.assertEqual(len(meanings), 12)
        self.assertEqual(collections.Counter(meanings.values()), {1: 6, -1: 6})
        text, _, _ = items(17, 4, 'exam', 1)[0]
        verbs = words(text)
        self.assertEqual(len(verbs), 2)
        self.assertIsNone(features(text, {}))
        self.assertIsNotNone(features(text, meanings))
        self.assertIsNone(features('Kein passender Text.', meanings))
        changed = text.replace(verbs[0], 'unbekanntesverb')
        self.assertIsNone(features(changed, meanings))
        custom = dict(meanings, unbekanntesverb=-1)
        self.assertEqual(features(changed, custom)['meaning_0'], -1.0)

    def test_labels_and_split_partition(self):
        meanings = vocabulary(42)
        for family in range(5):
            previous = set()
            for split, count in [('school', 250), ('offer', 100), ('exam', 128 if family == 4 else 64)]:
                rows = items(42, family, split, count)
                self.assertEqual(len(rows), count)
                self.assertEqual(len({t for t, _, _ in rows}), count)
                self.assertEqual(collections.Counter((a, r) for _, a, r in rows),
                                 {(a, r): count // 4 + (2 * a + r < count % 4)
                                  for a in range(2) for r in range(2)})
                combinations = set()
                for text, answer, reason in rows:
                    numbers = list(map(int, re.findall(r'\d+', text)))
                    if family == 2:
                        numbers = [numbers[0], numbers[1], numbers[4]]
                    combinations.add(tuple(numbers))
                    signs = [meanings[w] for w in words(text)]
                    if family == 0:
                        a, b, c = numbers
                        self.assertGreaterEqual(a + signs[0] * b, 0)
                        expected = (int(a + signs[0] * b >= c), int(a >= c))
                    elif family == 1:
                        a, b, c = numbers
                        expected = (int(a + signs[0] * b <= c), int(a <= c))
                    elif family == 2:
                        a, b, c = numbers
                        expected = (int((a + signs[0] * b) % 24 >= c), int(a >= c))
                    elif family == 3:
                        a, b, c, d, e = numbers
                        expected = (int(d + (a >= b) * signs[0] * c >= e), int(a >= b))
                    else:
                        a, b, c, d, e, f, g = numbers
                        middle = a + (a >= b) * signs[0] * c
                        expected = (int(f + (middle >= d) * signs[1] * e >= g), int(a >= b))
                    self.assertEqual((answer, reason), expected)
                    self.assertIsNotNone(features(text, meanings))
                self.assertFalse(previous & combinations)
                previous |= combinations

    def test_new_causal_structure_can_change_second_condition(self):
        meanings = vocabulary(27)
        examples = items(27, 4, 'exam', 128)
        affected = 0
        for text, _, _ in examples:
            a, b, c, d, *_ = map(int, re.findall(r'\d+', text))
            sign = meanings[words(text)[0]]
            affected += (a >= b) and ((a >= d) != (a + sign * c >= d))
        self.assertGreater(affected, 0)

    def test_repeatable_large_and_invalid_requests(self):
        self.assertEqual(items(12, 0, 'school', 20), items(12, 0, 'school', 20))
        self.assertEqual(len(items(12, 0, 'school', 5000)), 5000)
        for args in [(0, 5, 'school', 1), (0, 0, 'other', 1),
                     (0, 0, 'school', -1), (0, 0, 'school', 10001)]:
            with self.assertRaises(ValueError):
                items(*args)


if __name__ == '__main__':
    unittest.main()
