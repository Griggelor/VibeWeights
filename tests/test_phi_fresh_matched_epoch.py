import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import probe_phi_fresh_matched_epoch as p


class PlanTest(unittest.TestCase):
    def test_exact_plan_and_mutations(self):
        plan = p.read(p.MANIFEST)
        self.assertIs(type(p.plan(plan)), bool)
        for key, value in (('steps', 32), ('segment_ends', [4, 16]),
                           ('historical_recovery', True), ('assessment_authorized', True),
                           ('enabled', 1), ('arms', ['a']), ('pilot_reports', {})):
            other = copy.deepcopy(plan)
            other[key] = value
            with self.assertRaises(RuntimeError):
                p.plan(other)

    def test_chain_rejects_splice_and_target_change(self):
        schedule = [(0, {'id': str(i)}) for i in range(16)]
        tokens = {'red': [1, 2], 'blue': [3, 2]}
        def target(row, arm):
            return ('red', 'blue')
        steps = [dict(row=str(i), epoch=0, positive='red', negative='blue',
                      target_tokens=[1, 2], wrong_tokens=[3, 2],
                      before=str(i), after=str(i+1),
                      receipt=dict(steps=1, source_parameters_updated=0))
                 for i in range(8)]
        def check(s, end=8, method='ce'):
            return p.check_chain(s, schedule, tokens, target, method, 'a', '0', end, 1., .5)
        self.assertEqual(check(steps), '8')
        self.assertEqual(check([], 0), '0')
        for key, value in (('before', 'other'), ('row', 'other'), ('target_tokens', [3, 2]), ('after', '4')):
            bad = copy.deepcopy(steps)
            bad[4][key] = value
            with self.assertRaises(RuntimeError):
                check(bad)
        with self.assertRaises(RuntimeError):
            check(steps[:-1])
        with self.assertRaises(KeyError):
            check(steps, method='contrastive')
