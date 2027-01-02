import json
import os
import subprocess
import sys
import unittest

from vibeweights.splice12 import basis, infer


class SpliceTests(unittest.TestCase):
    def test_examples_and_short_words(self):
        self.assertEqual(infer([["a", "first2", True], ["b", "last3", False]],
                               "abcd", "wxyz"), "baxyz")
        self.assertEqual(infer([["b", "drop_first", False], ["b", "drop_last", False]],
                               "hello", "cat"), "atca")
        self.assertEqual(infer([["a", "drop_first", False]], "X", "y"), "")
        self.assertEqual(infer([["a", "first3", False]], "Hi", "y"), "Hi")

    def test_all_models_against_independent_reference(self):
        models = basis()
        self.assertEqual(len(models), 812)
        self.assertEqual(len({json.dumps(m) for m in models}), len(models))
        words = {"a": "Abcdef", "b": "Wxyz"}
        def reference(fragment):
            source, part, reverse = fragment
            word = words[source]
            parts = {"all": word, "first1": word[:1], "first2": word[:2],
                     "first3": word[:3], "last1": word[-1:], "last2": word[-2:],
                     "last3": word[-3:], "drop_first": word[1:], "drop_last": word[:-1]}
            value = parts[part]
            return ''.join(reversed(value)) if reverse else value
        for model in models:
            self.assertEqual(infer(model, *words.values()), ''.join(map(reference, model)))
            self.assertEqual(infer(json.loads(json.dumps(model)), *words.values()),
                             ''.join(map(reference, model)))
        # Ordering by explicitly stated complexity, independent of generator order.
        scores = [sum((part != "all") + reverse for _, part, reverse in model)
                  + len(model) - 1 for model in models]
        self.assertEqual(scores, sorted(scores))

    def test_determinism_and_fresh_models(self):
        expected = json.dumps(basis(), separators=(',', ':'))
        for seed in ('1', '123'):
            env = dict(os.environ, PYTHONHASHSEED=seed)
            actual = subprocess.check_output(
                [sys.executable, '-B', '-c',
                 'import json; from vibeweights.splice12 import basis; '
                 'print(json.dumps(basis(), separators=(",", ":")))'], env=env, text=True)
            self.assertEqual(actual.rstrip('\n'), expected)
        first = basis()
        first[0][0][0] = 'broken'
        self.assertEqual(json.dumps(basis(), separators=(',', ':')), expected)

    def test_invalid_inputs(self):
        good = [["a", "all", False]]
        for a, b in [('', 'a'), ('a', ''), ('é', 'a'), ('ab1', 'x'),
                     ('a b', 'x'), ('a\n', 'x'), (None, 'a'), (1, 'a')]:
            with self.subTest(a=a, b=b), self.assertRaises(ValueError):
                infer(good, a, b)
        bad = [None, [], {}, [good[0]] * 3, [('a', 'all', False)],
               [['a', 'all']], [['c', 'all', False]], [['a', 'first4', False]],
               [['a', 'all', 0]], [['a', 'first1', True]],
               [[[], 'all', False]], [['a', {}, False]], [['a', 'all', None]]]
        for model in bad:
            with self.subTest(model=model), self.assertRaises(ValueError):
                infer(model, 'abc', 'def')


if __name__ == '__main__':
    unittest.main()
