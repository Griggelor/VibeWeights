import copy
import json
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import patch

try:
    import numpy as np
except ImportError:
    np = None

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
if np is not None:
    import switch11al as s


@unittest.skipIf(np is None, "optional numpy")
class Switch11ALTest(unittest.TestCase):
    def test_gate_independent_sets_and_rare_requirement(self):
        x = np.zeros((8, 1))
        old = np.zeros((8, 1))
        teacher = np.column_stack((np.zeros(8), np.ones(8)))
        model = {'mean': [0, 0], 'scale': [1, 1], 'w': [[0], [0]], 'b': [0],
                 'out': [[0, 0]], 'bias': [-10, 10]}
        batches = {n: (x, old, teacher.copy()) for n in ('challenge', 'representative', 'rare')}
        self.assertEqual(s._evaluate(model, batches)['decision'], 'pass')
        batches['representative'][2][0, 0] = 1
        self.assertEqual(s._evaluate(model, batches)['decision'], 'reject')
        batches['representative'][2][0, 0] = 0
        batches['rare'] = (x[:7], old[:7], teacher[:7])
        self.assertEqual(s._evaluate(model, batches)['decision'], 'insufficient_rare')

    def test_real_shared_network_learns_two_teacher_outputs(self):
        rng = np.random.default_rng(42)
        x = rng.normal(size=(512, 2))
        old = np.zeros((512, 1))
        target = np.column_stack((x[:, 0] > 0, x[:, 1] > 0)).astype(float)
        model = s._fit(x, old, target, 4)
        self.assertEqual(np.asarray(model['out']).shape, (48, 2))
        self.assertLess(np.count_nonzero((s._predict(model, x, old) >= .5) != target), 20)

    def test_run_routes_copy_and_disjoint_draws(self):
        teacher = types.ModuleType('teach11af')
        teacher.TARGETS = [1]
        teacher.text = lambda t, k: str(k)
        teacher.tokens = lambda prompt: (None, None, prompt)
        def require(value, message):
            if not value:
                raise AssertionError(message)
        teacher.require = require
        tags = []
        def draw(t, k, n, tag):
            tags.append(tag)
            rng = np.random.default_rng(sum(map(ord, tag)))
            return rng.normal(size=(n, 2)), np.zeros((n, 1)), np.zeros(n)
        teacher.draw = draw
        teacher.extend = lambda x, old, paths: np.column_stack((old, x[:, 0] > 0))
        recall = types.ModuleType('vibeweights.recall11af')
        recall.estimate = lambda memory, n: np.zeros(n)
        recall.pick = lambda losses: int(np.argmin(losses))
        keys = [str(k) for k in (1, 36, 37, 38, 39)]
        first = {'state': {'paths': []}, 'full': {k: {} for k in keys}}
        book = {'state': {'paths': [1]}, 'newest': {k: 1 for k in keys}, 'extra': {'rare': [1, 2]}}
        saved = copy.deepcopy((first, book))
        # Prefix of the true model has only the original route.
        teacher.extend = lambda x, old, paths: np.column_stack([old] + ([x[:, 0] > 0] if paths else []))
        with patch.dict(sys.modules, {'teach11af': teacher, 'vibeweights.recall11af': recall}):
            result = s.run(types.SimpleNamespace(seed=42), first, first, book)
        self.assertEqual((first, book), saved)
        self.assertEqual(len(tags), len(set(tags)))
        self.assertEqual(result['groups']['stable']['eligible'], 1)
        self.assertEqual(result['groups']['stable']['restored'], 1)
        self.assertEqual(result['groups']['stable']['sets']['rare']['cases'], 64)
        self.assertLess(len(json.dumps(result)), 7000)


if __name__ == '__main__':
    unittest.main()
