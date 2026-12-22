"""Small synthetic tests; these do not run the official lineage trial."""
import importlib.util
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'scripts'), str(ROOT / 'src')]
HAS_NUMPY = importlib.util.find_spec('numpy') is not None
if HAS_NUMPY:
    import trial_source11u as trial


@unittest.skipUnless(HAS_NUMPY, 'numpy is not installed')
class SourceTests(unittest.TestCase):
    def setUp(self):
        self.events = [(None, (0, 0), (i % 2, 0), False, 'a') for i in range(125)]
        self.votes = [[[.9, .1], [.1, .1]] for _ in self.events]
        self.order = [0, 1]

    def test_budgets_and_nonoverlap(self):
        for mode, windows in [('full', 5), ('sparse', 2), ('adaptive', 1), ('never', 0), ('disagree', 0), ('uncertainty', 0)]:
            state, trace, stats = trial.play(mode, self.events, self.votes, self.order)
            self.assertEqual(stats['audit_windows'], windows)
            self.assertEqual(stats['audits'], 25 * windows)
            self.assertEqual(stats['decisions'], 125)
            self.assertEqual(stats['net'], round(stats['hits']-.04*(stats['queries']+stats['audits']), 2))
            self.assertIsNone(json.loads(state)[2])

    def test_restart_and_withdrawal(self):
        state, path, _ = trial.play('full', self.events, self.votes, self.order)
        first, prefix, _ = trial.play('full', self.events, self.votes, self.order, stop=13)
        self.assertIsNotNone(json.loads(first)[2])
        resumed, suffix, _ = trial.play('full', self.events, self.votes, self.order, start=first)
        self.assertEqual((resumed, prefix+suffix), (state, path))
        revised, suffix, _ = trial.play('full', self.events, self.votes, self.order, start=first, omit=31)
        clean, path2, stats = trial.play('full', self.events, self.votes, self.order, omit=31)
        self.assertEqual((revised, prefix+suffix), (clean, path2))
        self.assertEqual(stats['withdrawn_windows'], 1)
        self.assertEqual(json.loads(clean)[1]['audits'], 4)

    def test_current_and_future_labels_cannot_affect_first_decision_or_schedule(self):
        altered = [(x, report, (1-y[0], 1-y[1]), transition, world)
                   for x, report, y, transition, world in self.events]
        for mode in trial.MODES:
            a, pa, sa = trial.play(mode, self.events, self.votes, self.order, stop=1)
            b, pb, sb = trial.play(mode, altered, self.votes, self.order, stop=1)
            self.assertEqual(pa[0][1:3], pb[0][1:3])
            self.assertEqual(sa['audit_windows'], sb['audit_windows'])
            self.assertEqual(json.loads(a)[2], json.loads(b)[2])


if __name__ == '__main__':
    unittest.main()
