"""Synthetic checks for anonymous routing and delayed source audits."""
import json
import unittest

from vibeweights.advice11r import Router


class RouterTests(unittest.TestCase):
    forecasts = [(0.95, 0.95), (0.05, 0.05)]

    def test_pure_queries_and_modes(self):
        for mode, expected in [('always', True), ('never', False), ('disagree', True), ('learned', False)]:
            router = Router(2, mode)
            before = router.state()
            self.assertEqual(router.pick(), 0)
            self.assertEqual(router.ask(self.forecasts, (0, 0)), expected)
            self.assertEqual(router.state(), before)
        self.assertFalse(Router(2, 'disagree').ask([(0.1, 0.9), (0.2, 0.8)], (0, 1)))

    def test_router_switches_without_boundaries_and_uses_verified(self):
        router = Router(2, 'never')
        for _ in range(12):
            router.observe(self.forecasts, (0, 0))
        self.assertEqual(router.pick(), 1)
        for _ in range(30):
            router.observe(self.forecasts, (0, 0), verified=(1, 1))
        self.assertEqual(router.pick(), 0)

    def test_delayed_feedback_learns_in_all_modes(self):
        for mode in ('learned', 'always', 'disagree', 'never'):
            router = Router(2, mode)
            # Wrong first source favors snapshot zero; verified truth favors one.
            for _ in range(30):
                router.feedback(self.forecasts, (1, 1), 0, (0, 0))
            self.assertEqual(router.state()['audits'], 30)
            self.assertGreater(router.state()['coefficients'][0], 0)
            if mode == 'learned':
                self.assertTrue(router.ask(self.forecasts, (1, 1)))
        truthful = Router(2, 'learned')
        for _ in range(30):
            truthful.feedback(self.forecasts, (1, 1), 0, (1, 1))
        self.assertFalse(truthful.ask(self.forecasts, (1, 1)))

    def test_audit_uses_historical_choice_not_current_pick(self):
        a, b = Router(2, 'learned'), Router(2, 'learned')
        for _ in range(10):
            b.observe(self.forecasts, (0, 0))
        self.assertNotEqual(a.pick(), b.pick())
        a.feedback(self.forecasts, (1, 1), 0, (0, 0))
        b.feedback(self.forecasts, (1, 1), 0, (0, 0))
        self.assertEqual(a.state()['coefficients'], b.state()['coefficients'])
        self.assertEqual(a.state()['covariance'], b.state()['covariance'])

    def test_json_roundtrip_and_replay(self):
        a = Router(2, 'learned')
        a.observe(self.forecasts, (1, 1))
        a.feedback(self.forecasts, (1, 1), 0, (0, 0))
        snapshot = json.loads(json.dumps(a.state(), allow_nan=False))
        b = Router.restore(snapshot)
        self.assertEqual(a.state(), b.state())
        for _ in range(3):
            self.assertEqual(a.pick(), b.pick())
            self.assertEqual(a.ask(self.forecasts, (0, 0)), b.ask(self.forecasts, (0, 0)))
            a.observe(self.forecasts, (0, 0))
            b.observe(self.forecasts, (0, 0))
            a.feedback(self.forecasts, (1, 1), 0, (0, 0))
            b.feedback(self.forecasts, (1, 1), 0, (0, 0))
        self.assertEqual(a.state(), b.state())
        snapshot['errors'][0] = 100
        self.assertNotEqual(snapshot, b.state())

    def test_validation(self):
        router = Router(2, 'learned')
        before = router.state()
        for call in (lambda: router.ask([(1, 0)], (0, 1)),
                     lambda: router.observe([(float('nan'), 0), (0, 1)], (0, 1)),
                     lambda: router.feedback(self.forecasts, (0, 1), 2, (0, 1)),
                     lambda: router.observe(self.forecasts, (0, 2))):
            with self.assertRaises(ValueError):
                call()
        self.assertEqual(before, router.state())
        with self.assertRaises(ValueError):
            Router.restore({'version': 1})


if __name__ == '__main__':
    unittest.main()
