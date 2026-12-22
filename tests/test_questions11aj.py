import json
import unittest
from unittest.mock import patch

try:
    import numpy as np
    from vibeweights import questions11aj as q
except ImportError:
    np = None


@unittest.skipIf(np is None, 'numpy is optional')
class QuestionsAJTest(unittest.TestCase):
    def test_registered_pair_and_strict_threshold(self):
        plan = q.prediction(np.array([.6, .4, .1]))
        self.assertEqual((plan['first'], plan['alternative']), (0, 1))
        self.assertFalse(q.changes_pair(plan, [0, .1, 0]))
        self.assertTrue(q.changes_pair(plan, [0, .3, 0]))
        self.assertTrue(q.changes_prediction(plan, [0, 0, .6]))
        self.assertFalse(q.changes_prediction(plan, [0, .1, 0]))

    def test_record_selects_take_without_truth_and_preregisters_first(self):
        class Head:
            def scores(self, x):
                return np.array([[.7, .3]])
            def _normalize(self, x):
                return x
        exp = object.__new__(q.Experiment)
        exp.head = Head()
        exp.bank = np.array([[0.], [1.]])
        exp.bank_scores = np.array([[.1, .9], [.9, .1]])
        arr = np.zeros((29, 48, 64))
        sequence = []
        original = q.prediction
        def register(scores):
            sequence.append('register')
            return original(scores)
        def measure(frames):
            sequence.append('feature')
            return (np.array([0.]),)
        with patch.object(q, 'feature', side_effect=measure), patch.object(q, 'prediction', side_effect=register):
            a = exp.record((0, 4, arr, arr), 0, False, False)
            b = exp.record((1, 4, arr, arr), 0, False, False)
        self.assertEqual(sequence[:4], ['feature', 'register', 'feature', 'feature'])
        self.assertEqual(a['answers'], b['answers'])
        self.assertEqual(a['sources'], b['sources'])
        self.assertNotEqual(a['rewards'], b['rewards'])

    def test_lazy_only_extracts_selected_help(self):
        class Head:
            def scores(self, x): return np.array([[.7, .3]])
            def _normalize(self, x): return x
        exp = object.__new__(q.Experiment)
        exp.head = Head()
        exp.bank = np.array([[0.]])
        exp.bank_scores = np.array([[.1, .9]])
        arr = np.zeros((29, 48, 64))
        for arm, expected in [('direct', 1), ('window', 2), ('sensor', 2), ('take', 1), ('abstain', 1)]:
            policy = {'table': {}, 'fallback': [int(a == arm) for a in q.ARMS]}
            with patch.object(q, 'feature', return_value=(np.array([0.]),)) as measured:
                chosen, answer, count, lookups = exp.lazy((0, 5, arr, arr), False, False, .5, policy)
            self.assertEqual(chosen, arm)
            self.assertEqual(measured.call_count, expected)
            self.assertEqual(count, expected)
            self.assertEqual(lookups, int(arm == 'take'))

    def test_context_is_recomputed_without_changing_original(self):
        rows = [dict(coarse=0, margin=.3, context=1)]
        self.assertEqual(q.configure(rows, 1.)[0]['context'], 0)
        self.assertEqual(rows[0]['context'], 1)

    def test_multiple_withdrawals_remove_linked_records_and_reload(self):
        rows = [dict(scene=i, sources=[f'scene:{i}', 'shared'], context=0, rewards=rewards)
                for i, rewards in enumerate(([-1, 1, -1, 1, 0], [-1, -1, 1, 1, 0], [1, -1, -1, -1, 0]))
                for _ in range(4)]
        full = q.fit_policy(rows)
        reduced = q.withdraw(rows, ['scene:0', 'scene:1'])
        self.assertEqual(len(reduced), 4)
        rebuilt = q.fit_policy(reduced)
        self.assertEqual(q.choose(full, 0), 'take')
        self.assertEqual(q.choose(rebuilt, 0), 'direct')
        self.assertEqual(rebuilt, q.fit_policy(json.loads(json.dumps(reduced))))
        self.assertEqual(q.withdraw(rows, ['shared']), [])

    def test_distinct_costs_and_counts(self):
        rows = [dict(context=0, rewards=[-1, 1, 1, 1, 0])]
        policy = q.fit_policy(rows)
        self.assertEqual(q.choose(policy, 0), 'window')
        self.assertEqual(q.evaluate(rows, policy, 'window')['utility'], .98)
        self.assertEqual(q.evaluate(rows, policy, 'sensor')['utility'], .92)
        self.assertEqual(q.evaluate(rows, policy, 'take')['utility'], .85)

if __name__ == '__main__':
    unittest.main()
