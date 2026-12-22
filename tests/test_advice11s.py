"""Checks for independently audited branch learning and replay."""
import json
import sys
import unittest
from pathlib import Path

from vibeweights.advice11s import Router


class FutureTests(unittest.TestCase):
    forecasts = [(0.9, 0.9), (0.1, 0.1)]

    def test_future_branch_learns_actual_delayed_hit_difference(self):
        router = Router(2)
        window = [(self.forecasts, (1, 1), (1, 1))] * 8
        before = router.state()['errors']
        probe = Router(2)
        gain = probe.feedback_window([.5, .5], self.forecasts, (0, 0), (1, 1), window)
        features = probe._features(probe._forecasts(self.forecasts), (0, 0))
        self.assertAlmostEqual(probe.state()['coefficients'][0], gain/(1+sum(x*x for x in features)))
        for _ in range(30):
            gain = router.feedback_window([.5, .5], self.forecasts, (0, 0), (1, 1), window)
            self.assertGreater(gain, 0)
        self.assertEqual(router.state()['errors'], before)
        self.assertTrue(router.ask(self.forecasts, (0, 0)))
        self.assertEqual(router.state(), Router.restore(json.loads(json.dumps(router.state()))).state())

    def test_truthful_report_yields_zero_and_validation_is_atomic(self):
        router = Router(2)
        window = [(self.forecasts, (0, 0), (1, 1))] * 8
        self.assertEqual(router.feedback_window([.5, .5], self.forecasts, (1, 1), (1, 1), window), 0)
        before = router.state()
        with self.assertRaises(ValueError):
            router.feedback_window([.5, .5], self.forecasts, (1, 1), (1, 1), window[:7])
        self.assertEqual(before, router.state())


try:
    import numpy  # noqa: F401
except ImportError:
    numpy = None


@unittest.skipIf(numpy is None, 'numpy unavailable')
class TrialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
        import trial_source11s
        cls.trial = trial_source11s

    def test_delayed_audit_and_restart_with_withdrawal(self):
        events = [(None, (0, 0), (1, 1) if i == 80 else (0, 0), False, 'same')
                  for i in range(128)]
        forecasts = [[(.9, .9), (.1, .1)] for _ in events]
        play = self.trial.play
        saved, path, stats = play('future', events, forecasts, [0, 1])
        self.assertEqual(stats['audits'], 8*9)
        self.assertEqual(stats['audit_windows'], 8)
        proof = self.trial.replay(events, forecasts, [0, 1], saved, path)
        self.assertTrue(proof['restart'] and proof['withdrawal'])
        self.assertEqual(proof['removed'], 80)
        # The label at 80 cannot affect any decision before its audit delivery.
        changed = list(events)
        changed[80] = (None, (0, 0), (0, 0), False, 'same')
        _, other, _ = play('future', changed, forecasts, [0, 1], stop=89)
        self.assertEqual(path[:89], other)
        for mode in self.trial.MODES:
            _, _, counts = play(mode, events, forecasts, [0, 1])
            self.assertEqual(counts['audits'], 72)


if __name__ == '__main__':
    unittest.main()
