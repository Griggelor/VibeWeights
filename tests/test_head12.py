import itertools
import json
import os
import subprocess
import sys
import unittest

from vibeweights.head12 import fit, score, valid


class HeadTests(unittest.TestCase):
    def test_linear_generalization_and_order(self):
        rows = [(f'{i:06b}', (i >> 5) & 1) for i in range(0, 64, 2)]
        model = fit(rows, 'linear')
        self.assertTrue(valid(model))
        self.assertEqual(model, fit(rows[::-1], 'linear'))
        self.assertTrue(all((score(model, f'{i:06b}') > 0) == bool(i & 32) for i in range(64)))
        self.assertEqual(model, json.loads(json.dumps(model)))

    def test_hidden_xor_on_unseen_inputs(self):
        rows = [(f'{i:06b}', ((i >> 5) ^ (i >> 4)) & 1) for i in range(0, 64, 4)]
        model = fit(rows, 'hidden')
        self.assertTrue(valid(model))
        self.assertTrue(all((score(model, f'{i:06b}') > 0) == bool(((i >> 5) ^ (i >> 4)) & 1) for i in range(64)))
        self.assertGreater(abs(model['weights'][6]), 0.1)

    def test_invalid_input_and_model(self):
        for rows, kind in [([], 'linear'), ([('000000', True)], 'linear'), ([('abc', 1)], 'linear'), ([('000000', 0)], 'other')]:
            with self.assertRaises(ValueError):
                fit(rows, kind)
        for m in [{}, {'kind': 'linear', 'bias': 0, 'weights': [float('nan')] * 6}, {'kind': 'linear', 'bias': float('inf'), 'weights': [0] * 6}, {'kind': 'linear', 'bias': 0, 'weights': [0] * 5}]:
            self.assertFalse(valid(m))
            with self.assertRaises(ValueError):
                score(m, '000000')
        with self.assertRaises(ValueError):
            score(fit([('000000', 0)], 'linear'), '00000x')

    def test_stdlib_isolated_inference(self):
        model = fit([('000000', 0), ('100000', 1)], 'hidden')
        path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src', 'vibeweights', 'head12.py'))
        code = "import importlib.util,json,sys; s=importlib.util.spec_from_file_location('head',sys.argv[1]); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); model=json.loads(sys.argv[2]); assert m.valid(model); assert m.score(model,'100000')>0; assert 'numpy' not in sys.modules"
        subprocess.run([sys.executable, '-I', '-S', '-c', code, path, json.dumps(model)], check=True)


if __name__ == '__main__':
    unittest.main()
