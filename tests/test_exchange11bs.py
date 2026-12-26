import unittest
import numpy as np

from vibeweights.exchange11bs import exchange, Experience, Handoff
from vibeweights.capsule11bo import export_head
from vibeweights.expert11bn import Specialist
from vibeweights.population11bn import Population
from vibeweights.sensor11bm import Sensor
from exchange11bs import paired


class Exchange(unittest.TestCase):
    def setUp(self):
        zeros = tuple(np.zeros(s, np.float32) for s in ((480, 80), 80, (80, 10), 10))
        self.root = Population(Sensor(zeros)).encode()
        self.offers = []
        for partner in range(3):
            pair = []
            for digit in (1, 2):
                p = Population.decode(self.root)
                gate = np.zeros(481, np.float32)
                gate[partner] = 1
                head = Sensor((*p.base.weights[:3], np.eye(10, dtype=np.float32)[digit]))
                pair.append(export_head(p, p.add(Specialist(p.base, head, gate))))
            self.offers.append(pair)
        self.x = np.zeros((135, 480))
        self.x[:12, 0] = 1
        self.x[12:20, 1] = 1
        self.y = np.zeros(135, int)
        self.y[:7] = 1
        self.y[7:12] = self.y[12:20] = 2

    def choose(self, arm, experience=Experience(), **kwargs):
        state, info = exchange(Handoff.pack(self.root, (None,)*3, experience.encode()), self.offers,
                        self.x, kwargs.get('labels', self.y), arm, 0)
        return *state.unpack(), info

    def test_decisions_and_history_effect(self):
        expected = {'inherited': (0, 0), 'current': (1, 1), 'fixed': (1, 1),
                    'random': (0, 0), 'isolated': None}
        for name, result in expected.items():
            weights, slots, history, info = self.choose(name, Experience(3, 9, 0))
            self.assertEqual([[7, 5], [0, 8], [0, 0]], info['gains'])
            self.assertEqual(result, info['choice'])
            self.assertEqual(Experience(6, 16, 13), Experience.decode(history))
            self.assertEqual(int(result is not None), len(Population.decode(weights).keys))
            self.assertEqual(result is None, slots == (None,)*3)

    def test_historical_success_cannot_force_harm(self):
        for arm in ('inherited', 'current', 'fixed', 'random'):
            weights, _, _, info = self.choose(arm, Experience(3, 390, 390), labels=np.zeros(135, int))
            self.assertIsNone(info['choice'])
            self.assertEqual(self.root, weights)

    def test_pair_requires_two_digits(self):
        hits = np.ones(600, bool)
        self.assertEqual(600, paired(hits))
        hits[0] = False
        self.assertEqual(598, paired(hits))
        hits[200:] = False
        self.assertEqual(0, paired(hits))

    def test_reject_incomplete_or_corrupt_history(self):
        data = Experience(6, 2, 4).encode()
        for bad in (data[:-1], data[:12]+b'\xff'+data[13:]):
            with self.assertRaises(ValueError):
                Experience.decode(bad)
        for obj in (Experience(1, 2, 3), Experience(3, 406, 0)):
            with self.assertRaises(ValueError):
                obj.encode()
        with self.assertRaises(ValueError):
            self.choose('inherited', labels=np.ones(134, int))

    def test_member_order_bound_at_handoff(self):
        from dataclasses import replace
        record, slots, history, _ = self.choose('current')
        state = Handoff.pack(record, slots, history)
        self.assertEqual((record, slots, history), state.unpack())
        for forged in (replace(state, members=slots[1:]+slots[:1]),
                       replace(state, experience=Experience().encode()),
                       replace(state, model=self.root)):
            with self.assertRaises(ValueError):
                forged.unpack()

    def test_private_blocks_separated_across_successors(self):
        from exchange11bs import prepare
        from unittest.mock import patch
        x = np.broadcast_to(np.arange(3000).reshape(6, 10, 50, 1),
                            (6, 10, 50, 480)).astype(float)
        inputs = [set(), set()]
        for side in range(2):
            def track(a, b):
                inputs[side].update(a[:, 0])
                return np.zeros(481, np.float32)
            with patch('exchange11bs.founder', return_value=self.root), \
                    patch('exchange11bs.boundary', side_effect=track):
                for _, _, _, check, labels, _, _ in prepare(x, (0, 1, 2), 32000+side*1000, side):
                    self.assertEqual(len(labels), 75)
                    inputs[side].update(check[:, 0])
            self.assertEqual(len(inputs[side]), 495)
        self.assertFalse(inputs[0] & inputs[1])
