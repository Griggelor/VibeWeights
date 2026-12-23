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
    import switch11am as s


@unittest.skipIf(np is None, 'optional numpy')
class Switch11AMTest(unittest.TestCase):
    def test_gate_requires_independent_zero_errors_and_rare_coverage(self):
        sets = {n: {'cases': 8, 'mismatch': [0, 0]} for n in ('challenge', 'representative', 'rare')}
        self.assertEqual(s._decision(sets), 'pass')
        sets['representative']['mismatch'][1] = 1
        self.assertEqual(s._decision(sets), 'reject')
        sets['representative']['mismatch'][1] = 0
        sets['rare']['cases'] = 7
        self.assertEqual(s._decision(sets), 'insufficient_rare')

    def test_experience_changes_forecast_and_shared_private_fit(self):
        rng = np.random.default_rng(42)
        x = rng.normal(size=(512, 2))
        old = np.zeros((len(x), 1))
        target = np.column_stack((x[:, 0] > 0, x[:, 1] > 0)).astype(float)
        model = s._fit(x, old, target, 4)
        pred = s._predict(model, x, old)
        self.assertEqual(len(model['private']), 2)
        self.assertLess(np.count_nonzero((pred >= .5) != target), 120)
        confident = np.full((20, 2), .9)
        good, _ = s._calibrate(confident, np.ones((20, 2)))
        bad, _ = s._calibrate(confident, np.zeros((20, 2)))
        self.assertGreater(s._forecast(confident, bad).mean(), s._forecast(confident, good).mean())

    def test_run_preserves_books_and_uses_disjoint_samples(self):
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
        teacher.extend = lambda x, old, paths: np.column_stack([old] + ([x[:, 0] > 0] if paths else []))
        recall = types.ModuleType('vibeweights.recall11af')
        recall.estimate = lambda memory, n: np.zeros(n)
        recall.pick = lambda losses: int(np.argmin(losses))
        keys = [str(k) for k in (1, 36, 37, 38, 39)]
        first = {'state': {'paths': []}, 'full': {k: {} for k in keys}}
        book = {'state': {'paths': [1]}, 'newest': {k: 1 for k in keys}}
        saved = copy.deepcopy((first, book))
        with patch.dict(sys.modules, {'teach11af': teacher, 'vibeweights.recall11af': recall}):
            result = s.run(types.SimpleNamespace(seed=42), first, first, book)
        self.assertEqual((first, book), saved)
        self.assertEqual(len(tags), len(set(tags)))
        self.assertEqual(result['groups']['stable']['restored'], 1)
        self.assertEqual(result['groups']['stable']['sets']['rare']['cases'], 64)
        self.assertLess(len(json.dumps(result)), 7000)


if __name__ == '__main__':
    unittest.main()
