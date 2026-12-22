import json
import unittest
from unittest.mock import patch

try:
    import numpy as np
    from vibeweights import questions11ai as q
except ImportError:
    np = None


@unittest.skipIf(np is None, 'numpy is optional')
class QuestionsTest(unittest.TestCase):
    def test_actor_split_uses_paired_identity(self):
        rows = {k: [] for k in ('train', 'cal', 'test')}
        pairs = {k: [] for k in rows}
        for person in range(7):
            old = 'train' if person < 4 else 'cal' if person == 4 else 'test'
            a = np.zeros((29, 48, 64)); b = np.ones_like(a)
            rows[old].extend([(0, person, 1, a), (0, person, 5, b)])
            pairs[old].append((0, a[:24], b[:24]))
        groups = q.episodes(rows, pairs)
        self.assertEqual([[e[1] for e in groups[k]] for k in groups], [[0, 1, 2], [3, 4], [5, 6]])
        pairs['test'][0] = (0, pairs['test'][0][1].copy(), pairs['test'][0][2])
        with self.assertRaises(ValueError): q.episodes(rows, pairs)

    def test_attempt_is_lazy_and_charges_separate_calls(self):
        exp = object.__new__(q.Experiment)
        class Head:
            def scores(self, x): return np.array([[x[0, 0], 1-x[0, 0]]])
        exp.head = Head()
        exp.grouping = np.array([0, 1])
        scene = (0, 0, np.zeros((29,48,64)), np.ones((29,48,64)))
        def measure(frames): return (np.array([frames.mean()]),)
        with patch.object(q, 'feature', side_effect=measure) as measured:
            for action, expected in [('direct', 1), ('window', 2), ('sensor', 2), ('clarify', 1), ('abstain', 1)]:
                counts = {k: 0 for k in (*q.ACTIONS, 'features')}
                before = measured.call_count
                q.Experiment.attempt(exp, scene, False, False, True, 1, action, counts)
                self.assertEqual(measured.call_count-before, expected)
                self.assertEqual(counts['features'], expected)
                self.assertEqual(counts[action], 1)


    def test_clarification_only_changes_direction(self):
        exp = object.__new__(q.Experiment)
        exp.grouping = np.array([0, 1])
        class Head:
            def scores(self, x): return np.array([[1., 0.]])
        exp.head = Head()
        counts = {k: 0 for k in (*q.ACTIONS, 'features')}
        with patch.object(q, 'feature', return_value=(np.array([0.]),)):
            # The predicted class is 0, even though the teacher's class is 1.
            scene = (1, 0, np.zeros((29,48,64)), np.zeros((29,48,64)))
            _, answer = exp.attempt(scene, False, False, True, 1, 'clarify', counts)
            self.assertEqual(answer, 1)  # 0 XOR direction 1; truth is 1 XOR 1 = 0
            self.assertNotEqual(answer, int(exp.grouping[scene[0]]) ^ 1)

    def test_calibration_all_combinations_and_window(self):
        exp = object.__new__(q.Experiment)
        exp.grouping = np.array([0, 1])
        class Head:
            def scores(self, x): return np.array([[1., 0.]])
        exp.head = Head()
        first = np.broadcast_to(np.arange(29)[:, None, None], (29, 48, 64)).copy()
        scene = (0, 0, first, first.copy())
        seen = []
        def measure(frames):
            seen.append(frames[:, 0, 0].copy())
            return (np.array([0.]),)
        with patch.object(q, 'feature', side_effect=measure):
            records, counts = q.calibrate(exp, [scene])
        self.assertEqual(len(records), 16)
        self.assertEqual(counts['features'], 16 * 7)
        self.assertEqual(seen[2].tolist(), list(range(4, 24)))

    def test_removed_scene_variants_and_restart(self):
        records = [dict(scene=0, key='a', rewards=[-1, 1, 1, 1, 0]) for _ in range(4)]
        records += [dict(scene=1, key='a', rewards=[1, -1, -1, 1, 0]) for _ in range(4)]
        remaining = [r for r in records if r['scene'] != 0]
        full = q.fit_policy(records, .25)
        rebuilt = q.fit_policy(remaining, .25)
        restarted = q.fit_policy(json.loads(json.dumps(remaining)), .25)
        self.assertEqual(q.choose(full, 'a'), 'clarify')
        self.assertEqual(q.choose(rebuilt, 'a'), 'direct')
        self.assertEqual(rebuilt, restarted)
        self.assertEqual(len(remaining), 4)

if __name__ == '__main__': unittest.main()
