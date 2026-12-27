import unittest

from scripts.choose11eh2 import choose


class SelectionTests(unittest.TestCase):
    def test_repeated_unknowns_and_update(self):
        self.assertEqual(choose(['old'], ['old red blue', 'red green', 'blue yellow'], 2),
                         ('old red blue', 'blue yellow'))

    def test_secondary_and_lexical_ties(self):
        self.assertEqual(choose([], ['one two three', 'one four', 'one five six'], 1),
                         ('one five six',))
        self.assertEqual(choose([], ['zoo', 'ant'], 2), ('ant', 'zoo'))

    def test_empty_duplicates_and_iterators(self):
        self.assertEqual(choose(iter(()), iter(()), 2), ())
        self.assertEqual(choose([], ['a', 'a', 'b'], 8), ('a', 'b'))
        self.assertEqual(choose([], ['a'], 0), ())

    def test_invalid_inputs(self):
        for sentence in ('', 'Upper', 'two  spaces', 'punctuation!', 3):
            with self.subTest(sentence=sentence), self.assertRaises(ValueError):
                choose([], [sentence], 1)
        for budget in (-1, True, 1.5):
            with self.subTest(budget=budget), self.assertRaises(ValueError):
                choose([], [], budget)
        with self.assertRaises(ValueError):
            choose([''], [], 0)


if __name__ == '__main__':
    unittest.main()
