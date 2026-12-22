import json
import unittest

from vibeweights.return11p import Controller


def votes_for(winner, n=10):
    # The correct rule predicts one; all other rules predict zero.
    head = {None: int(winner is None)}
    head.update({i: int(i == winner) for i in range(n)})
    return [dict(head), dict(head)]


class ReturnTests(unittest.TestCase):
    def test_budget_and_prediction_precede_learning(self):
        for mode, expected in [('adaptive', 8), ('random', 8), ('full', 22)]:
            c = Controller([None, 0], [1, 1], mode=mode, budget=4)
            votes = votes_for(1)
            self.assertEqual(c.predict(votes), (0, 0))
            result = c.observe(votes, [1, 1])
            self.assertEqual(result['evaluated'], expected)
            self.assertFalse(result['changed'])
            with self.assertRaises(ValueError):
                c.observe(votes, [1, 1])

    def test_switch_and_revisit_without_schedule(self):
        for mode in ('adaptive', 'random', 'full'):
            c = Controller([0, 0], [0, 0], mode=mode, budget=6)
            alarms = []
            for winner in (0, 8, 0):
                for _ in range(120):
                    votes = votes_for(winner)
                    c.predict(votes)
                    alarms.append(c.observe(votes, [1, 1])['alarm'])
                self.assertEqual(c.choices, (winner, winner), mode)
            self.assertTrue(any(alarms), mode)

    def test_gradual_drift_and_late_candidate(self):
        c = Controller([0, 0], [0, 0], budget=4)
        for t in range(250):
            # Rule 0 degrades while rule 9 improves gradually, deterministically.
            threshold = min(9, t // 20)
            winner = 9 if t % 10 < threshold else 0
            votes = votes_for(winner)
            c.predict(votes)
            c.observe(votes, [1, 1])
        self.assertEqual(c.choices, (9, 9))
        # A newly available rule also gets exploration and can become selected.
        for _ in range(150):
            votes = votes_for(12, n=13)
            c.predict(votes)
            c.observe(votes, [1, 1])
        self.assertEqual(c.choices, (12, 12))

    def test_json_round_trip_including_pending_prediction(self):
        c = Controller([0, None], [1, 1], mode='random', budget=4)
        for i in range(30):
            votes = votes_for(i % 3)
            c.predict(votes)
            c.observe(votes, [1, 1])
        votes = votes_for(2)
        c.predict(votes)
        restored = Controller.restore(json.loads(json.dumps(c.state())))
        self.assertEqual(c.observe(votes, [1, 1]), restored.observe(votes, [1, 1]))
        for i in range(50):
            votes = votes_for(i % 4)
            self.assertEqual(c.predict(votes), restored.predict(votes))
            self.assertEqual(c.observe(votes, [1, 1]), restored.observe(votes, [1, 1]))
        self.assertEqual(c.state(), restored.state())

    def test_short_archives_and_input_validation(self):
        c = Controller([None, None], [None, None], budget=6)
        votes = [{None: 0, 1: 1}, {None: 1}]
        self.assertEqual(c.predict(votes), (0, 1))
        with self.assertRaises(ValueError):
            c.observe([{None: 1}, {None: 1}], [0, 1])
        self.assertEqual(c.observe(votes, [0, 1])['evaluated'], 3)
        with self.assertRaises(ValueError):
            Controller([None, None], [None, None], budget=0)


if __name__ == '__main__':
    unittest.main()
