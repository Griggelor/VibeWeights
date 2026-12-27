"""Small independent checks for the offline PT11EV arithmetic audit."""
from collections import Counter
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import counter11ev as audit


class CounterTests(unittest.TestCase):
    def test_exact_and_greedy_can_diverge(self):
        values = {'a': 5, 'b': 7, 'c': 7, 'd': -1}
        prices = {'a': 2, 'b': 3, 'c': 3, 'd': 1}
        self.assertEqual(audit.exhaustive(values, prices), ('b', 'c'))
        self.assertEqual(audit.ratio(values, prices), ('a', 'b'))
        self.assertEqual(audit.exhaustive({'a': 0, 'd': -1}, prices), ())
        self.assertEqual(audit.ratio(values, prices, 1), ())

    def test_ties_prefer_cost_then_key(self):
        prices = {'c': 2, 'b': 1, 'a': 1}
        values = {'c': 5, 'b': 5, 'a': 5}
        self.assertEqual(audit.exhaustive(values, prices, 1), ('a',))
        self.assertEqual(audit.exhaustive({'c': 5, 'b': 5}, prices, 2), ('b',))

    def test_sequential_evidence_of_two_visits(self):
        # Restart predicts 1/4 * 2/5, continuation 2/5 * 3/6.
        prior = [(1., [2, 1, 1, 1])]
        updated = audit.update_periods(prior, {('campus', 0): 2})
        self.assertEqual(prior, [(1., [2, 1, 1, 1])])
        self.assertEqual([row for _, row in updated], [[3, 1, 1, 1], [4, 1, 1, 1]])
        self.assertAlmostEqual(updated[0][0], 1/19)
        self.assertAlmostEqual(updated[1][0], 18/19)

    def test_correction_changes_one_vote_and_never_traffic(self):
        state = audit.Experience()
        key = 'campus', 0
        state.update(0, [key], {key: 'alpha'}, {key: False}, Counter({key: 20}), {key: .25})
        with self.assertRaisesRegex(ValueError, 'premature'):
            state.ratings(0)
        for t in (1, 2):
            good, bad, _, _ = state.ratings(t)
            self.assertEqual((good['alpha'], bad['alpha']), (0, 1))
        good, bad, _, _ = state.ratings(3)
        self.assertEqual((good['alpha'], bad['alpha']), (1, 0))
        self.assertEqual(state.channels[key], 20)

    def test_last_window_unobserved_and_unused(self):
        state = audit.Experience()
        a, b, c = audit.KEYS[:3]
        state.update(19, (a, b, c), dict.fromkeys((a, b, c), 'beta'),
                     dict.fromkeys((a, b, c), False), Counter({a: 1, b: 3}),
                     {a: .249, b: .374, c: .375})
        # One skipped, two pending initial reports, one pending correction.
        self.assertEqual(state.counts, dict(skipped=1, first=0, corrected=0, unused=1, pending=3))
        self.assertEqual(state.ratings(22)[0]['beta'], 1)

    def test_role_flip_preserves_topic_counts(self):
        left = audit.traffic(121, 10, 'stable', 77)
        right = audit.traffic(121, 10, 'role', 77)
        self.assertEqual(sum(left.values()), 32)
        for w, b in audit.KEYS:
            self.assertEqual(left[w, b], right[w, 1-b])
        self.assertNotEqual(left, audit.traffic(121, 10, 'stable', 5))

    def test_scoring_charges_only_wrong_purchases(self):
        a, b, c = audit.KEYS[:3]
        self.assertEqual(audit.test_score([a, b], {a: False, b: True},
                                          Counter({a: 7, b: 3, c: 22})), (7, 3, -5))

    def test_rebound_silent_run_cannot_impersonate_joint(self):
        pin = audit.digest(audit.initial_model())
        row = dict(seed=121, policy='silent', group='stable', turns=[[pin, []] for _ in range(20)],
                   reviews=dict(first=0, corrected=0, skipped=0, unused=0), pending=0,
                   state='a'*64, traffic=200, journal=1000)
        row['binding'] = audit.digest(row)
        report = dict(row, events=0, old=40, choices=audit.digest([[]]*20), model=pin, trajectory=[0]*10,
                      early_spend=0, early_bought=0, early_errors=0, bought=0,
                      spent=0, right=0, wrong=0, net=0, open=320, errors=0)
        self.assertEqual(audit.audit_row('stable', 'silent', 121, row, report, {}), 0)
        with self.assertRaisesRegex(ValueError, 'wrong'):
            audit.audit_row('stable', 'silent', 121, row, report | {'wrong': False}, {})
        with self.assertRaisesRegex(ValueError, 'trajectory'):
            audit.audit_row('stable', 'silent', 121, row, report | {'trajectory': [1]*10}, {})
        del row['binding']
        row['policy'] = 'joint'
        row['binding'] = report['binding'] = audit.digest(row)
        with self.assertRaisesRegex(ValueError, 'selection'):
            audit.audit_row('stable', 'joint', 121, row, report, {})
