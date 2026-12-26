from unittest import TestCase
from unittest.mock import patch

import numpy as np
from calibrate11bv import bt, paired
from vibeweights.sensor11bm import Sensor
from vibeweights.population11bn import Population


class Calibration(TestCase):
    def test_separate_recording_blocks(self):
        x = np.broadcast_to(np.arange(3000).reshape(6, 10, 50, 1), (6, 10, 50, 480))
        founder = Population(Sensor(tuple(np.zeros(s, np.float32)
                                          for s in ((480, 80), 80, (80, 10), 10)))).encode()
        calls = []
        def check(mode, training, calibration, gate, *, shrink):
            self.assertTrue(shrink)
            a, b = training[:, 0], calibration[:, 0]
            self.assertEqual(len(set(a) | set(b)), 200)
            self.assertEqual(set(a % 50), set(range(16)))
            self.assertEqual(set(b % 50), {20, 23, 26, 29})
            self.assertEqual(len(set(np.r_[a, b] // 500)), 1)
            calls.append(mode)
        with patch.object(bt.lab, 'founder', return_value=founder), \
                patch.object(bt.lab, 'boundary', return_value=np.zeros(481, np.float32)), \
                patch.object(bt.lab, 'reserve_threshold', return_value=0.), \
                patch.object(bt.rt, 'fit', check), patch.object(bt, 'STEPS', ()):
            bt.line(x, (0, 1, 2), 67780, None, shrink=True, separate=True)
        self.assertEqual(tuple(calls), bt.rt.MODES)

    def test_control_must_match(self):
        arms = {name: dict(sha256='id', counts=[0], bytes=1) for name in ('bo', 'frozen')}
        a = dict(seed=1, steps=6, old=[0], voices=[1], arms=arms)
        paired([a], [a])
        paired([dict(a, old=(0,))], [a])
        with self.assertRaises(ValueError):
            paired([dict(a, voices=[2])], [a])
        with self.assertRaises(ValueError):
            paired([], [a])
