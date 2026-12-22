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
import switch11aj as s


@unittest.skipIf(np is None, 'optional numeric dependencies')
class SwitchTest(unittest.TestCase):
    def test_targeting_and_net(self):
        p = np.zeros((272, 2))
        p[100:200, 1] = 1
        self.assertEqual(s._target(p, 0, 1, 48), list(range(100, 148)))
        self.assertEqual(s._net([1, 0, 0], [0, 1, 0], [0, 0, 0]), 0)
        self.assertEqual(s._net([1, 1, 0], [0, 0, 1], [0, 0, 0]), 1)

    def test_route_only_compared_candidates(self):
        pick = lambda loss: int(np.argmin(loss))
        loss = np.array([.3, .2, .0])
        self.assertEqual(s._route(True, 0, 1, 2, loss, pick), 1)
        self.assertEqual(s._route(False, 0, 1, 2, loss, pick), 2)

    def test_run_budget_isolation_and_fresh_evaluation(self):
        calls, draws = [], []
        teacher = types.ModuleType('teach11af')
        teacher.TARGETS = [1]
        teacher.text = lambda t, k: str(k)
        teacher.tokens = lambda prompt: (None, None, prompt)
        teacher.require = lambda ok, msg: None if ok else (_ for _ in ()).throw(AssertionError(msg))
        def draw(t, k, n, tag, *args):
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
        recall.estimate = lambda row, n: np.asarray(row['error'][:n])
        recall.pick = lambda losses: int(np.argmin(losses))
        keys = [str(k) for k in [1, 36, 37, 38, 39]]
        first = {'state': {'paths': []}, 'full': {k: {'mass': [1], 'error': [0]} for k in keys}}
        book = {'state': {'paths': ['new']}, 'newest': {}}
        before = copy.deepcopy((first, book))
        with patch.dict(sys.modules, {'teach11af': teacher, 'vibeweights.recall11af': recall}):
            result = s.run(None, first, first, book)
        self.assertEqual((first, book), before)
        self.assertEqual(calls, [48, 96, 96, 96, 96, 48, 48] * 5)
        self.assertEqual(len(set(draws)), 20)
        stable = result['groups']['stable']
        self.assertEqual(stable['paid_per_arm'], 144)
        self.assertEqual(stable['hits']['holdback'], 128)
        self.assertEqual(stable['selection_bias']['independent']['cases'], 48)
        self.assertEqual(stable['selection_bias']['fresh']['cases'], 128)
        self.assertLess(len(json.dumps(result, separators=(',', ':'))), 7000)


if __name__ == '__main__':
    unittest.main()
