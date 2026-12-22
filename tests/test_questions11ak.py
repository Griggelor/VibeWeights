import json
import unittest
from unittest.mock import patch

try:
    import numpy as np
    from vibeweights import questions11ak as q
    from vibeweights import questions11aj as aj
except ImportError:
    np = None


@unittest.skipIf(np is None, 'numpy is optional')
class QuestionsAKTest(unittest.TestCase):
    def test_online_balanced_nested_schedule(self):
        for start in range(0, 40, 4):
            selected = {c: {i for i in range(start, start + 4) if q.selected(i, c)} for c in q.COVERAGES}
            self.assertEqual([len(selected[c]) for c in q.COVERAGES], [2, 3, 4])
            self.assertTrue(selected[50] <= selected[75] <= selected[100])
        self.assertNotEqual([q.selected(i, 50) for i in range(4)],
                            [q.selected(i, 50) for i in range(4, 8)])

    def test_lazy_help_reads_only_selected_source_without_truth(self):
        class Head:
            def scores(self, x): return np.array([[.7, .3]])
            def _normalize(self, x): return x
        exp = object.__new__(aj.Experiment)
        exp.head = Head()
        exp.bank = np.array([[0.]])
        exp.bank_scores = np.array([[.1, .9]])
        frames = np.zeros((29, 48, 64))
        for arm, calls in [('direct', 0), ('window', 1), ('sensor', 1), ('take', 0)]:
            with patch.object(aj, 'feature', return_value=(np.array([0.]),)) as measured:
                a = q.answer(exp, (0, 5, frames, frames), False, False, np.array([0.]), np.array([.7, .3]), arm)
                b = q.answer(exp, (1, 5, frames, frames), False, False, np.array([0.]), np.array([.7, .3]), arm)
            self.assertEqual(a, b)
            self.assertEqual(measured.call_count, calls * 2)
            self.assertEqual(a[2:], (calls, int(arm == 'take')))

    def test_withdrawal_rebuilds_threshold_and_policy(self):
        rows = [dict(scene=i, sources=[f'scene:{i}', f'window:{i}', f'sensor:{i}', 'take:1'],
                     coarse=0, margin=m, rewards=r) for i, m, r in
                [(0, .1, [-1, 1, -1, -1, 0]), (1, .2, [-1, 1, -1, -1, 0]),
                 (2, .8, [1, -1, -1, -1, 0]), (3, .9, [1, -1, -1, -1, 0])]]
        before, _, _ = q.rebuild(rows)
        remaining = aj.withdraw(rows, ['scene:0', 'scene:1'])
        after, cases, policy = q.rebuild(remaining)
        self.assertEqual(len(remaining), 2)
        self.assertGreater(after, before)
        self.assertEqual(q.choose(policy, cases[0]['context']), 'direct')
        self.assertEqual((after, cases, policy), q.rebuild(json.loads(json.dumps(remaining))))
        self.assertEqual(aj.withdraw(rows, ['take:1']), [])

    def test_margin_increase_is_not_improvement(self):
        out = q.blank()
        q.update(out, 'window', (1, .8, 1, 0), 0, .2, 0)
        self.assertEqual((out['margin_increased'], out['margin_up_harmed'], out['improved']), (1, 1, 0))
        self.assertAlmostEqual(out['utility'], -1.02)

    def test_paired_coverage_without_future_or_labels(self):
        class Head:
            def scores(self, x): return np.array([[.51, .49]])
            def _normalize(self, x): return x
        exp = object.__new__(aj.Experiment)
        exp.head = Head()
        exp.bank = np.array([[0.]])
        exp.bank_scores = np.array([[.1, .9]])
        frames = np.zeros((29, 48, 64))
        scenes = [(i % 2, 5, frames, frames) for i in range(2)]
        policy = {'table': {}, 'fallback': [1, 0, 0, 0]}
        with patch.object(aj, 'feature', return_value=(np.array([0.]),)):
            result = q.evaluate(exp, scenes, .1, policy)
        self.assertEqual(result['uncertain'], 8)
        for coverage in q.COVERAGES:
            group = result['coverages'][str(coverage)]
            self.assertEqual(group['learned']['answered'], coverage * 8 // 100)
            for arm in q.ARMS:
                self.assertEqual(group[arm]['answered'], group['learned']['answered'])
        with patch.object(aj, 'feature', return_value=(np.array([0.]),)):
            paired = q.evaluate(exp, scenes, .001, policy, .1)
        self.assertEqual(paired['uncertain'], 8)


if __name__ == '__main__':
    unittest.main()
