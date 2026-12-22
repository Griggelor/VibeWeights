import unittest

from oracle11p import truth, validate


class Oracle11PTests(unittest.TestCase):
    def test_world_formulas(self):
        episode = ({'x': 7, 'y': 3}, [('x', 'y', 5, -1, 2)], 3)
        self.assertEqual(truth(episode, 'classic'), (0, 1))
        self.assertEqual(truth(episode, 'plus'), (1, 1))
        self.assertEqual(truth(episode, 'scale'), (0, 1))

    def test_plus_inactive_write_counts_for_source_lag(self):
        episode = ({'x': 1, 'y': 4, 'z': 0}, [
            ('y', 'x', 4, 1, 2),  # x = 3
            ('z', 'x', 1, 1, 1),  # inactive, writes 3
            ('x', 'z', 2, 1, 1),  # second latest x = 3, not initial 1
        ], 2)
        self.assertEqual(truth(episode, 'plus'), (1, 1))

    def test_scale_inactive_write_counts_for_target_lag(self):
        episode = ({'x': 3, 'y': 0, 'z': 0}, [
            ('x', 'y', 1, 1, 2),  # y = 4
            ('z', 'y', 1, 1, 1),  # inactive, writes initial y = 0
            ('x', 'y', 1, 1, 1),  # second latest y = 4, stores 6
        ], 6)
        self.assertEqual(truth(episode, 'scale'), (1, 1))

    def test_validator_rejects_bad_size_and_world(self):
        with self.assertRaises(AssertionError):
            validate([], {}, 'classic')
        with self.assertRaises(AssertionError):
            truth(({'x': 0, 'y': 0}, [('x', 'y', 0, 1, 1)], 0), 'unknown')


if __name__ == '__main__':
    unittest.main()
