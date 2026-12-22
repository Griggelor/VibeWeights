"""Synthetic tests only; no official host runs."""
import importlib.util
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'scripts'), str(ROOT/'src')]
if importlib.util.find_spec('numpy') is not None:
    import trial_source11v as trial


@unittest.skipUnless(importlib.util.find_spec('numpy') is not None, 'numpy unavailable')
class Tests(unittest.TestCase):
    def setUp(self):
        self.events = [(None, (0, 0), (i%2, 0), i%31==0, 'w') for i in range(160)]
        self.votes = [[[.9, .1], [.1, .1]] for _ in self.events]
        self.order = [0, 1]

    def test_restart_and_withdrawal(self):
        state, path, stats, checkpoints = trial.play('learned', self.events, self.votes, self.order, snapshots=True)
        first, prefix, _, _ = trial.play('learned', self.events, self.votes, self.order, stop=13)
        resumed, suffix, _, _ = trial.play('learned', self.events, self.votes, self.order, start=first)
        self.assertEqual((state, path), (resumed, prefix+suffix))
        revised, tail, _, _ = trial.play('learned', self.events, self.votes, self.order, start=first, omit=20)
        clean, full, _, _ = trial.play('learned', self.events, self.votes, self.order, omit=20)
        self.assertEqual((revised, prefix+tail), (clean, full))
        self.assertLessEqual(stats['queries'], 128)
        self.assertEqual(stats['net'], round(stats['hits']-.04*stats['queries'], 2))
        impact = trial.causal(self.events, self.votes, self.order, path, checkpoints)
        self.assertGreater(len(impact['selected']), 0)
        self.assertEqual(impact['horizons']['24']['checks'], len(impact['selected']))

    def test_first_decision_cannot_see_truth(self):
        altered = [(x, r, (1-y[0], y[1]), t, w) for x,r,y,t,w in self.events]
        for mode in ('learned', 'never', 'all', 'disagree'):
            a = trial.play(mode, self.events, self.votes, self.order, stop=1)[1][0]
            b = trial.play(mode, altered, self.votes, self.order, stop=1)[1][0]
            self.assertEqual(a[1:3], b[1:3])

    def test_random_budget(self):
        _, _, stats, _ = trial.play('random', self.events, self.votes, self.order, random_indices=[1, 3, 5])
        self.assertEqual(stats['queries'], 3)


if __name__ == '__main__': unittest.main()
