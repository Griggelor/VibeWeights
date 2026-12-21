import json
import unittest

from vibeweights.discovery11n import Search


def example(i):
    x = {f'input-{j}': float(((i * (j + 3)) % 23) - 11) for j in range(15)}
    return x, int(x['input-0'] + x['input-1'] > 0)


class SearchTests(unittest.TestCase):
    def test_equal_budget_and_prospective_activation(self):
        flat, deep = Search('flat', 48), Search('deep', 48)
        for i in range(32):
            x, y = example(i)
            for s in (flat, deep):
                s.observe(x, y, .5)
        self.assertEqual(flat.stats()['searched'], deep.stats()['searched'])
        self.assertEqual(flat.stats()['searched'], 48)
        self.assertEqual(deep.stats()['active'], 0)
        self.assertEqual(deep.predict(example(32)[0], .37), .37)
        for i in range(32, 1000):
            x, y = example(i)
            for s in (flat, deep):
                s.observe(x, y, .5)
        self.assertEqual(flat.stats()['searched'], deep.stats()['searched'])
        self.assertGreater(deep.stats()['nested'], 0)
        self.assertGreater(deep.stats()['reused'], 0)
        self.assertEqual(flat.stats()['nested'], 0)
        self.assertTrue(all(isinstance(a, str) and isinstance(b, str)
                            for _, a, b in (r['expr'] for r in flat.rules)))

    def test_replay_and_changing_budget(self):
        a = Search('deep', 17)
        for i in range(500):
            x, y = example(i)
            a.observe(x, y, .5)
        b = Search.restore(json.loads(json.dumps(a.state(), allow_nan=False)))
        self.assertEqual(a.state(), b.state())
        a.budget = b.budget = 9
        for i in range(500, 1000):
            x, y = example(i)
            self.assertEqual(a.predict(x, .5), b.predict(x, .5))
            a.observe(x, y, .5)
            b.observe(x, y, .5)
        self.assertEqual(a.state(), b.state())

    def test_underperforming_programs_are_reusable(self):
        s = Search()
        for i in range(500):
            x = {'a': float(i % 9), 'b': float(i % 7), 'c': float(i % 5)}
            y = (i // 7) % 2
            s.observe(x, y, float(y))  # A perfect baseline leaves programs behind.
        self.assertEqual(s.stats()['active'], 0)
        self.assertGreater(s.stats()['underperforming_reused'], 0)

    def test_learns_a_combined_signal(self):
        s = Search()
        correct = 0
        for i in range(500):
            x = {'a': float(i % 19 - 9), 'b': float(i % 13 - 6)}
            y = int(x['a'] + x['b'] > 0)
            if i >= 300:
                correct += s.predict(x, .5) == y
            s.observe(x, y, .5)
        self.assertGreater(correct, 180)
        self.assertEqual(s.stats()['active'], 1)

    def test_missing_features_and_unrepresentable_program(self):
        s = Search()
        for i in range(150):
            s.observe({('a' if i % 2 else 'b'): 1e200}, i % 2, .5)
        json.dumps(s.state(), allow_nan=False)
        self.assertIsInstance(s.predict({}, .5), (int, float))

    def test_validates_inputs_and_budget(self):
        with self.assertRaises(ValueError):
            Search(budget=-1)
        s = Search()
        with self.assertRaises(ValueError):
            s.observe({'x': float('nan')}, 0, .5)
        with self.assertRaises(ValueError):
            s.observe({'x': 1.0}, 3, .5)


if __name__ == '__main__':
    unittest.main()
