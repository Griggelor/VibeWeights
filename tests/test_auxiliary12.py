import json
from pathlib import Path
import random
import subprocess
import sys
import unittest

from vibeweights import auxiliary12 as aux


class AuxiliaryTests(unittest.TestCase):
    def setUp(self):
        rng = random.Random(147)
        self.xs = rng.sample([(i, j, k) for i in range(10)
                              for j in range(10) for k in range(10)], 192)
        self.ys = [13 + 2*i - j + k for i, j, k in self.xs]
        self.features = [[(i - 4)*20, (j - 4)*20, (k - 4)*20] * 64
                         for i, j, k in self.xs[:96]]

    def test_transfer_no_features_needed_after_training(self):
        xs, ys = self.xs[:96], self.ys[:96]
        plain = aux.train(xs, ys)
        model = aux.train(xs, ys, self.features)
        self.assertNotEqual(model['hidden'], plain['hidden'])
        shuffled = aux.train(xs, ys, self.features[::-1])
        self.assertNotEqual(model['hidden'], shuffled['hidden'])
        self.assertEqual(plain, aux.train(xs, ys))
        for fitted in (plain, model):
            self.assertEqual(set(fitted), {'hidden', 'output'})
            self.assertEqual(len(fitted['output']), 33)
            self.assertEqual([len(row) for row in fitted['hidden']], [4]*32)
            decoded = json.loads(json.dumps(fitted, allow_nan=False))
            errors = [abs(aux.predict(decoded, x) - y)
                      for x, y in zip(self.xs[96:], self.ys[96:])]
            self.assertLess(sum(errors), 48)
        # Import the actual module in a fresh interpreter without site packages.
        command = """import json, sys
sys.path.insert(0, sys.argv[1])
from auxiliary12 import predict
print(predict(json.load(sys.stdin), [7, 0, 3]))
assert 'numpy' not in sys.modules
"""
        answer = subprocess.check_output(
            [sys.executable, '-I', '-S', '-B', '-c', command, str(Path(aux.__file__).parent)],
            input=json.dumps(model), text=True, timeout=15)
        self.assertEqual(int(answer), aux.predict(model, (7, 0, 3)))

    def test_outlier(self):
        labels = [14] * 95 + [999]
        model = aux.train(self.xs[:96], labels)
        self.assertLess(sum(abs(aux.predict(model, x) - 14) for x in self.xs[96:]), 48)

    def test_validation(self):
        x = [(1, 2, 3)]
        for args in [([], []), (x, []), ([(1, 2)], [1]), ([(1, 2, 10)], [3]),
                     (x, [True]), (x, [-1]), (x, [1000]), (x, [2], []),
                     (x, [2], [[1]*191]), (x, [2], [[128]*192]),
                     (x, [2], [[-128]*192]), (x, [2], [[0.5]*192])]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                aux.train(*args)
        model = dict(hidden=[[0.0]*4 for _ in range(32)], output=[0.0]*32 + [2.4])
        self.assertEqual(aux.predict(model, (9, 0, 9)), 24)
        with self.assertRaises(ValueError):
            aux.predict(model, (-1, 2, 1))
        model['hidden'][0][0] = float('nan')
        with self.assertRaises(ValueError):
            aux.predict(model, x[0])
