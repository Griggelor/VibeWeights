"""Consequential audit targets and deterministic delayed replay."""
from importlib.util import find_spec
import json
from pathlib import Path
import sys
import unittest

from vibeweights.advice11t import Router


class RouterTests(unittest.TestCase):
    def test_horizons_and_atomic_feedback(self):
        votes = [(.9, .9), (.1, .1)]
        future = [(votes, (1, 1), (1, 1))] * 24
        for mode in ('h1', 'h8', 'h24', 'combined'):
            router = Router(2, mode)
            before = router.state()['errors']
            gains = router.feedback_window([.5, .5], votes, (0, 0), (1, 1), future)
            self.assertGreater(gains[1], 0)
            self.assertEqual(router.state()['errors'], before)
            self.assertEqual(router.state(), Router.restore(json.loads(json.dumps(router.state()))).state())
            state = router.state()
            with self.assertRaises(ValueError):
                router.feedback_window([.5, .5], votes, (0, 0), (1, 1), future[:-1])
            self.assertEqual(router.state(), state)
            self.assertEqual(router.feedback_window([.5, .5], votes, (1, 1), (1, 1), future), {1: 0, 8: 0, 24: 0})


@unittest.skipUnless(find_spec('numpy'), 'numpy needed')
class TrialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
        import trial_source11t
        cls.trial = trial_source11t

    def test_audit_delivery_and_replay(self):
        events = [(None, (0, 0), (1, 1) if i == 96 else (0, 0), False, 'same') for i in range(160)]
        votes = [[(.9, .9), (.1, .1)] for _ in events]
        play = self.trial.play
        saved, trace, stats = play('combined', events, votes, [0, 1])
        self.assertEqual(stats['audits'], 125)
        self.assertEqual(stats['audit_windows'], 5)
        proof = self.trial.replay(events, votes, [0, 1], saved, trace)
        self.assertTrue(proof['restart'] and proof['withdrawal'])
        self.assertEqual(proof['removed'], 96)
        changed = list(events)
        changed[96] = (None, (0, 0), (0, 0), False, 'same')
        _, other, _ = play('combined', changed, votes, [0, 1], stop=121)
        self.assertEqual([x[:3] for x in trace[:121]], [x[:3] for x in other])
        for mode in self.trial.MODES:
            _, _, counts = play(mode, events, votes, [0, 1])
            self.assertEqual(counts['audits'], 125)
            self.assertAlmostEqual(counts['net'], counts['hits']-.04*(counts['queries']+125))


if __name__ == '__main__':
    unittest.main()
