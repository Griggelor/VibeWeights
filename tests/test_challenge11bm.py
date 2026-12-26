"""Small counterchecks for the independent dialogue benchmark."""
from dataclasses import replace
import unittest

from challenge11bm import (CONDITIONS, FAMILIES, SEEDS, agents, case, complete,
                           parameters, stream)
from vibeweights.practice11bl import Practice


class ChallengeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.params = parameters()

    def test_strata_and_no_visible_change_signal(self):
        for seed in SEEDS:
            baseline = list(stream('stable', seed))
            for condition in CONDITIONS:
                rows = list(stream(condition, seed))
                self.assertEqual([(i, f, c.text) for i, f, c in rows],
                                 [(i, f, c.text) for i, f, c in baseline])
                for family in FAMILIES:
                    seen = set()
                    for phase in range(3):
                        items = [c for i, f, c in rows if f == family and i == phase]
                        self.assertEqual(len(items), 24)
                        self.assertEqual(sum(c.gold > 0 for c in items), 8)
                        self.assertTrue(all((c.gold > 0) == (c.decisive is None) for c in items))
                        visible = {c.text for c in items}
                        self.assertTrue(seen.isdisjoint(visible))
                        seen.update(visible)

    def test_unobservable_counterfactual(self):
        for family in FAMILIES:
            left, right = (agents(self.params, 33) for _ in range(2))
            for arm in left:
                a = case(family, 7, 0, False, 2)
                b = case(family, 7, 1, False, 2)
                self.assertEqual(a.text, b.text)
                before = None if arm == 'bc' else 0
                first_a, cost_a = complete(left[arm], a, before)
                first_b, cost_b = complete(right[arm], b, before)
                self.assertEqual(first_a, first_b)
                self.assertEqual(cost_a + cost_b, 3)

    def test_scorer_detects_wrong_cost_and_false_zero(self):
        item = case('fahrt', 18, 1, True, 8)
        self.assertEqual(item.gold, 104)
        for key in ('zeit', 'tempo'):
            agent = Practice(*self.params, seed=2)
            agent.choose = lambda options: key
            with self.assertRaisesRegex(AssertionError, 'incomplete'):
                complete(agent, replace(item, decisive=key), None)

        class Corrupt(Practice):
            def execute(self, text):
                result = super().execute(text)
                if result['kind'] == 'result':
                    result['value'] = False
                return result

        with self.assertRaisesRegex(AssertionError, 'incorrect'):
            complete(Corrupt(*self.params, seed=5), case('versand', 6, 0, False, 2), 0)

    def test_vector_blind_spot_in_frozen_rule(self):
        # Exploratory counterexample for BM v1, separate from the primary benchmark.
        # Revisit the expected extra question when adding vector-based features.
        from copy import deepcopy
        from vibeweights.adaptive11bm import AdaptivePractice
        from vibeweights.questions11bc import Conversation

        def dialogue(agent, vector, expected):
            answer = agent.execute('Messnotiz Plus | ' + vector)
            fields = []
            while answer['kind'] == 'missing':
                key = answer['field']
                self.assertNotIn(key, fields)
                fields.append(key)
                answer = agent.execute({'achse': 'Angabe achse X',
                                        'fehler': 'Angabe fehler 10 %'}[key])
            self.assertEqual(answer['kind'], 'result')
            self.assertAlmostEqual(answer['value'], expected)
            return len(fields)

        pair = [('0 1 0', .5), ('0.5 0.5 0.5', .7)]
        self.assertEqual([dialogue(Conversation(None, *self.params), *q) for q in pair], [1, 1])
        for seed in range(4):
            learner = AdaptivePractice(*self.params, seed=seed)
            for i in range(12):
                left, right = deepcopy(learner), deepcopy(learner)
                self.assertEqual(dialogue(left, *pair[0]) + dialogue(right, *pair[1]), 3)
                if i == 0:
                    self.assertEqual(left.policy.method(), right.policy.method())
                    self.assertAlmostEqual(sum(left.policy.method()[:3]), .95)
                learner = left if i % 2 else right
