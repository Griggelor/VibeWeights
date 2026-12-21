import random
import unittest

from vibeweights.hypotheses09 import choose, infer, revise, run_session, transfer

INITIAL = [((0, 0, 0), 0), ((1, 1, 1), 1)]
CANDIDATES = [(0, 0, 1), (1, 0, 0), (0, 1, 0), (1, 0, 1), (0, 1, 1)]


class HypothesisTests(unittest.TestCase):
    def test_inference_uses_all_observations(self):
        rules = infer(INITIAL)
        self.assertEqual(len(rules), 5)
        self.assertEqual({r.name for r in infer(INITIAL + [((1, 0, 0), 1)])},
                         {"feature0", "or01"})
        self.assertEqual(infer(INITIAL + [((0, 0, 0), 1)]), ())
        self.assertEqual(infer(INITIAL + [((1, 0, 0), None)]), rules)

    def test_no_zero_gain_queries_and_costs(self):
        rules = infer(INITIAL)
        for strategy in ("fixed", "random", "information"):
            q, cost = choose(rules, [(0, 0, 0), (1, 1, 1)], strategy, random.Random(3))
            self.assertIsNone(q)
            self.assertEqual(cost, {"eligibility_evaluations": 2, "selection_evaluations": 0})
            q, cost = choose(rules, [(0, 0, 0), (1, 0, 0)], strategy, random.Random(3))
            self.assertEqual(q, (1, 0, 0))
            self.assertEqual(cost["eligibility_evaluations"], 2)
        self.assertEqual(choose(rules, CANDIDATES, "random", random.Random(9)),
                         choose(rules, CANDIDATES, "random", random.Random(9)))

    def test_missing_and_conflict_abstain(self):
        rules = infer(INITIAL)
        for response, expected in ((None, "missing"), ("impossible", "conflict")):
            posterior, status = revise(rules, (1, 0, 0), response)
            self.assertEqual(status, expected)
            self.assertEqual(transfer(rules, posterior, (1, 1, 0)), (None, None))

    def test_hidden_parity_can_create_false_certainty(self):
        rules = infer(INITIAL)
        posterior, status = revise(rules, (1, 0, 0), 1)
        answer, confidence = transfer(rules, posterior, (1, 1, 0))
        self.assertEqual(status, "updated")
        self.assertEqual((answer, confidence), (1, 1.0))
        self.assertEqual(sum((1, 1, 0)) % 2, 0)

    def test_external_oracle_and_observation_budget(self):
        calls = []
        def observe(case):
            calls.append(case)
            return case[0]
        result = run_session(INITIAL, CANDIDATES, "information", observe, (1, 1, 0), 91021)
        self.assertEqual(calls, [result["question"]])
        self.assertEqual(result["observations_requested"], 1)
        calls.clear()
        result = run_session(INITIAL, [(0, 0, 0), (1, 1, 1)], "fixed", observe, (1, 1, 0), 91021)
        self.assertEqual(calls, [])
        self.assertEqual(result["status"], "no_informative_question")
        self.assertIsNone(result["answer"])

    def test_validation(self):
        with self.assertRaises(ValueError):
            infer([((0, 0, 2), 0)])
        with self.assertRaises(ValueError):
            choose(infer(INITIAL), [(1, 0, 0)] * 2, "fixed")
        with self.assertRaises(ValueError):
            choose(infer(INITIAL), CANDIDATES, "random")


if __name__ == "__main__":
    unittest.main()
