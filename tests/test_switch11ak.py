import copy
import json
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
try:
    import numpy as np
except ImportError:
    np = None
import switch11ak as s


@unittest.skipIf(np is None, 'optional numeric dependencies')
class SwitchTest(unittest.TestCase):
    def test_refutation_and_exact_rollback(self):
        def extend(x, old, paths):
            return np.column_stack([old] + [np.full(len(x), v) for v in paths])
        def require(ok, msg):
            if not ok:
                raise AssertionError(msg)
        book = {'state': {'paths': [1.]}, 'extra': {'rare': [1, 2]}}
        before = copy.deepcopy(book)
        x = np.zeros((3, 1))
        old = np.zeros((3, 1))
        discovery = extend(x, old, book['state']['paths'])
        result = s._consolidate(book, x, old, discovery, np.ones(3, dtype=bool), extend, require)
        self.assertEqual((result['tried'], result['refuted'], result['restored']), (1, 1, 1))
        self.assertEqual(book, before)
        duplicate = {'state': {'paths': [0.]}}
        self.assertEqual(s._consolidate(duplicate, x, old, discovery, np.zeros(3, dtype=bool), extend, require)['refuted'], 0)
        empty = {'state': {'paths': []}}
        self.assertEqual(s._consolidate(empty, x, old, discovery, np.zeros(3, dtype=bool), extend, require)['tried'], 0)

    def test_run_separate_samples_costs_and_isolation(self):
        calls, draws = [], []
        teacher = types.ModuleType('teach11af')
        teacher.TARGETS = [1]
        teacher.text = lambda t, k: str(k)
        teacher.tokens = lambda prompt: (None, None, prompt)
        def require(ok, msg):
            if not ok:
                raise AssertionError(msg)
        teacher.require = require
        def draw(t, k, n, tag):
            draws.append(tag)
            return np.zeros((n, 1)), np.ones((n, 1)), np.zeros(n, dtype=int)
        teacher.draw = draw
        def paid(y):
            ids = []
            def reply(indices):
                ids.extend(indices)
                calls.append(len(indices))
                return y[indices]
            return reply, ids
        teacher.paid = paid
        teacher.extend = lambda x, old, paths: np.column_stack([old] + [np.zeros(len(x)) for _ in paths])
        recall = types.ModuleType('vibeweights.recall11af')
        def observe(rows, prompt, outputs, y):
            n = outputs.shape[1]
            rows[prompt] = {'mass': [1] * n, 'error': list(((outputs - y[:, None]) ** 2).sum(axis=0))}
        recall.observe = observe
        recall.estimate = lambda row, n: np.pad(np.asarray(row['error'][:n]), (0, n-len(row['error'][:n])), constant_values=.25)
        recall.pick = lambda losses: int(np.argmin(losses))
        keys = [str(k) for k in [1, 36, 37, 38, 39]]
        first = {'state': {'paths': []}, 'full': {k: {'mass': [1], 'error': [0]} for k in keys}}
        book = {'state': {'paths': ['new']}, 'newest': {}}
        before = copy.deepcopy((first, book))
        with patch.dict(sys.modules, {'teach11af': teacher, 'vibeweights.recall11af': recall}):
            result = s.run(None, first, first, book)
        self.assertEqual((first, book), before)
        self.assertEqual(calls, ([48] * 9 + [128]) * 5)
        self.assertEqual(len(set(draws)), 25)
        row = result['groups']['stable']
        self.assertEqual(row['cost']['discovery_per_arm'], 48)
        self.assertEqual(row['cost']['confirmation_per_arm'], 48)
        self.assertEqual(row['hits']['dream'], 128)
        self.assertEqual(row['consolidation']['refuted'], 1)
        self.assertLess(len(json.dumps(result, separators=(',', ':'))), 7500)


if __name__ == '__main__':
    unittest.main()
