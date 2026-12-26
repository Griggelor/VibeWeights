import json
from unittest import TestCase
from unittest.mock import patch

from study11bi2 import Fixed, MARK, parameters, receipt, run
from vibeweights.assistant11bi import Local, Profile, request


class Assistant(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.params = parameters()

    def model(self, mode):
        obj = Local(mode, *self.params)
        obj.profiles[MARK] = Profile('json')
        return obj

    def test_minimal_public_payload(self):
        with patch('socket.socket', side_effect=AssertionError):
            for value in (12, 45):
                obj = self.model('targeted')
                t = Fixed()
                out = obj.solve(MARK, 3, value, 4, t, receipt)
                self.assertEqual(json.loads(t.log[0]), {'op': 'threshold', 'tariff': 3})
                self.assertEqual(json.loads(out['rendered']), {'answer': 4 if value < 43 else 0})
                self.assertNotIn(MARK, str(t.log))
            for bad in (-1, 8, True, MARK):
                with self.assertRaises(ValueError):
                    request(bad)

    def test_adversarial_answers(self):
        obj = self.model('weights')
        before = obj.snapshot()
        for value in (None, float('nan'), True, -1, 35, MARK):
            self.assertIsNone(obj.solve(MARK, 2, 35, 4, lambda q: value, receipt))
            self.assertEqual(before, obj.snapshot())
        self.assertIsNone(obj.solve(MARK, 2, 35, 4, Fixed('blocked'), receipt))
        self.assertEqual(obj.solve(MARK, 2, 35, 0, Fixed('blocked'), receipt)['value'], 0)

    def test_full_fixture_only(self):
        obj = self.model('full')
        t = Fixed()
        self.assertIsNone(obj.solve(MARK, 0, 10, 4, t, receipt))
        self.assertFalse(t.log)
        # A plausible yet false full answer is a real weakness of this control.
        bad = obj.solve(MARK, 0, 22, 4, Fixed('false'), receipt, public_fixture=True)
        self.assertEqual(bad['value'], 4)
        self.assertIsNone(self.model('targeted').solve(MARK, 0, 22, 4, Fixed('false'), receipt))

    def test_change_profile_and_remove(self):
        obj = self.model('weights')
        obj.profiles['B'] = Profile('plain')
        obj.profiles[MARK].change('plain')
        restored = Local.restore(obj.snapshot(), *self.params)
        self.assertEqual(restored.profiles[MARK].revision, 1)
        self.assertEqual(restored.profiles['B'].revision, 0)
        del restored.profiles[MARK]
        fresh = Local.restore(restored.snapshot(), *self.params)
        self.assertNotIn(MARK, fresh.snapshot())
        with self.assertRaises(KeyError):
            fresh.solve(MARK, 1, 22, 4, Fixed(), receipt)

    def test_counterexample(self):
        obj = self.model('weights')
        for k in (0, 1):
            obj.solve(MARK, k, 22, 4, Fixed(), receipt)
        self.assertFalse(obj.tuition.examples)
        self.assertIsNone(obj.solve(MARK, 6, 65, 4, Fixed('blocked'), lambda i, v: v == 69))
        self.assertEqual(obj.solve(MARK, 6, 65, 4, Fixed('blocked'), receipt)['origin'], 'weights')

    def test_ablation(self):
        report = run()
        self.assertNotIn(MARK, str(report))
        self.assertEqual((report['offline_before'], report['offline_exact'], report['nonlinear_errors']),
                         (0, 6, 1))
        a = report['arms']
        self.assertEqual([a[m]['calls'] for m in ['local','full','targeted','notes','weights']],
                         [0, 24, 24, 8, 2])
        self.assertEqual([a[m]['correct'] for m in ['local','full','targeted','notes','weights','static']],
                         [0, 24, 24, 24, 24, 18])
        self.assertLess(a['targeted']['request_bytes'], a['full']['request_bytes'])
