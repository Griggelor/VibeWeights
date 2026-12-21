import itertools
import unittest

from vibeweights.guard10 import (CASES, INITIAL, INTERIOR, choose, expanded_models,
                                 mechanisms, open_world_decision, original_models, run_session)


class GuardTests(unittest.TestCase):
    def test_complete_spaces_and_strata(self):
        mechanisms_set = set(mechanisms())
        original = {t for _, t in original_models()}
        expanded = {t for _, t in expanded_models()}
        self.assertEqual(len(mechanisms_set), 64)
        self.assertEqual(mechanisms_set, {(0, *bits, 1) for bits in itertools.product((0, 1), repeat=6)})
        self.assertEqual(len(original), 5)
        self.assertEqual(len(expanded), 11)
        self.assertTrue(original < expanded <= mechanisms_set)
        for name, table in expanded_models():
            for i, x in enumerate(CASES):
                if name.startswith('feature'):
                    expected = x[int(name[-1])]
                elif name.startswith('and'):
                    expected = x[int(name[-2])] & x[int(name[-1])]
                elif name.startswith('or'):
                    expected = x[int(name[-2])] | x[int(name[-1])]
                elif name == 'majority':
                    expected = int(sum(x) >= 2)
                else:
                    expected = sum(x) % 2
                self.assertEqual(table[i], expected)

    def test_vote_split_ties_and_challenge(self):
        models = original_models()
        for candidates in (INTERIOR, tuple(reversed(INTERIOR))):
            scores = {c: min(sum(t[CASES.index(c)] for _, t in models),
                             sum(1 - t[CASES.index(c)] for _, t in models)) for c in candidates}
            best = max(scores.values())
            self.assertEqual(choose(models, candidates), min(c for c in candidates if scores[c] == best))
        self.assertIsNone(choose(models, [CASES[0], CASES[-1]]))
        self.assertEqual(choose(models, [CASES[-1], CASES[0]], challenge=True), CASES[0])
        self.assertEqual(choose(models, INTERIOR, challenge=True), choose(models, INTERIOR))

    def test_budget_oracle_and_target_exclusion(self):
        for target in INTERIOR:
            candidates = tuple(c for c in INTERIOR if c != target)
            for budget in (1, 3):
                calls = []
                def observe(case):
                    calls.append(case)
                    return case[0]
                result = run_session(original_models(), INITIAL, candidates, budget, observe, target)
                self.assertLessEqual(len(calls), budget)
                self.assertEqual(len(calls), len(set(calls)))
                self.assertNotIn(target, calls)
                if result['answer'] is not None:
                    self.assertEqual(result['answer'], target[0])
        with self.assertRaises(ValueError):
            run_session(original_models(), INITIAL, INTERIOR, 1, lambda _: 0, INTERIOR[0])

    def test_fail_closed_and_ambiguity(self):
        target = INTERIOR[0]
        candidates = INTERIOR[1:]
        for observations, expected in ((INITIAL + ((target, None),), 'missing'),
                                       (INITIAL + ((CASES[0], 1),), 'conflict')):
            result = run_session(original_models(), observations, candidates, 1, lambda _: 0, target)
            self.assertEqual((result['status'], result['answer'], len(result['requests'])), (expected, None, 0))
        for response, expected in ((None, 'missing'), ('bad', 'conflict')):
            result = run_session(original_models(), INITIAL, candidates, 1, lambda _: response, target)
            self.assertEqual((result['status'], result['answer'], len(result['requests'])), (expected, None, 1))
        result = run_session(original_models(), INITIAL, candidates, 0, lambda _: 0, target)
        self.assertEqual((result['status'], result['answer']), ('unidentifiable', None))

    def test_challenge_detects_valid_binary_contradiction(self):
        # Two split questions identify feature0; then challenge its prediction.
        calls = []
        def observe(case):
            calls.append(case)
            return case[0] if len(calls) <= 2 else 1 - case[0]
        target = (1, 0, 0)
        candidates = tuple(c for c in INTERIOR if c != target)
        result = run_session(expanded_models(), INITIAL, candidates, 3, observe, target, True)
        self.assertEqual(len(calls), 3)
        self.assertEqual((result['status'], result['answer']), ('conflict', None))

    def test_unknown_mechanism_needs_evidence(self):
        for table in mechanisms():
            for case in INTERIOR:
                seen = tuple((x,y) for x,y in zip(CASES, table) if x != case)
                self.assertEqual(open_world_decision(seen, case), (None, "unidentified_mechanism"))
                y = table[CASES.index(case)]
                self.assertEqual(open_world_decision(seen+((case,y),), case), (y,"supported"))
                self.assertEqual(open_world_decision(((case,y),(case,1-y)), case), (None,"conflict"))
        with self.assertRaises(ValueError):
            run_session(original_models(), INITIAL+((INTERIOR[0],0),), INTERIOR[1:],
                        1, lambda _: 0, INTERIOR[0])

    def test_unseen_indistinguishability(self):
        a, b = (0, 0, 0, 0, 0, 0, 0, 1), (0, 1, 0, 0, 0, 0, 0, 1)
        expanded = {t for _, t in expanded_models()}
        self.assertNotIn(a, expanded)
        self.assertNotIn(b, expanded)
        target = INTERIOR[0]
        self.assertNotEqual(a[CASES.index(target)], b[CASES.index(target)])
        self.assertTrue(all(a[i] == b[i] for i, c in enumerate(CASES) if c != target))


if __name__ == '__main__':
    unittest.main()
