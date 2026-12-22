import types
import unittest
from unittest.mock import patch
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
try:
    import numpy as np
except ImportError:
    np = None
else:
    import switch11ai as s


@unittest.skipIf(np is None, 'optional numeric and media dependencies')
class SwitchTest(unittest.TestCase):
    def test_control_and_questions(self):
        y = np.zeros(48, dtype=int)
        a, b = np.zeros(48), np.zeros(48)
        a[:4] = 1
        self.assertTrue(s._decision(a, b, y))
        b[4] = 1
        self.assertFalse(s._decision(a, b, y))
        p = np.zeros((272, 2))
        p[100:150, 1] = 1
        self.assertEqual(s._sample(p, 0, 1, True), list(range(100, 148)))
        self.assertEqual(s._sample(p, 0, 0, False), list(range(64, 80))+list(range(240, 272)))

    def test_reestimate_is_restricted_and_fallback_uses_96(self):
        pick = lambda loss: int(np.argmin(loss))
        loss = np.array([0.3, 0.2, 0.0, 0.1])
        self.assertEqual(s._route(True, 2, 0, 1, loss, pick), 1)
        self.assertEqual(s._route(False, 2, 0, 1, loss, pick), 2)
        loss[0], loss[1] = 0.05, 0.2
        self.assertEqual(s._route(True, 2, 0, 1, loss, pick), 0)

    def test_run_budgets_and_isolation(self):
        paid_calls = []
        teacher = types.ModuleType('teach11af')
        teacher.TARGETS = [1]
        teacher.text = lambda t, k: str(k)
        teacher.tokens = lambda prompt: (None, None, prompt)
        teacher.require = lambda ok, msg: None if ok else (_ for _ in ()).throw(AssertionError(msg))
        def draw(t, k, n, tag, *args):
            return np.zeros((n, 1)), np.zeros((n, 1)), np.zeros(n, dtype=int)
        teacher.draw = draw
        def paid(y):
            ids = []
            def reply(indices):
                ids.extend(indices)
                paid_calls.append(len(indices))
                return y[indices]
            return reply, ids
        teacher.paid = paid
        teacher.extend = lambda x, old, paths: np.column_stack([old] + [np.ones(len(x)) for _ in paths])
        recall = types.ModuleType('vibeweights.recall11af')
        def observe(rows, prompt, outputs, y):
            n = outputs.shape[1]
            rows[prompt] = {'mass': [1]*n, 'error': list(((outputs-y[:, None])**2).sum(axis=0)), 'seen': len(y)}
        recall.observe = observe
        recall.estimate = lambda row, n: np.asarray(row['error'][:n])
        recall.pick = lambda losses: int(np.argmin(losses))
        keys = [str(k) for k in [1, 36, 37, 38, 39]]
        first = {'state': {'paths': []}, 'full': {k: {'mass': [1], 'error': [0], 'seen': 0} for k in keys}}
        book = {'state': {'paths': ['new']}, 'full': {}, 'newest': {}}
        import copy
        before = copy.deepcopy(first)
        with patch.dict(sys.modules, {'teach11af': teacher, 'vibeweights.recall11af': recall}):
            result = s.run(None, first, first, book)
        self.assertEqual(first, before)
        self.assertEqual(result['groups']['stable']['applications'], 128)
        self.assertEqual(result['groups']['revised']['paid_per_arm'], 384)
        self.assertEqual(paid_calls, [48]*30)
        self.assertEqual(result['groups']['stable']['hits']['renewed'], 128)


if __name__ == '__main__':
    unittest.main()
