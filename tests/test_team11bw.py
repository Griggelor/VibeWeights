from hashlib import sha256
from unittest import TestCase

import numpy as np

from vibeweights.expert11bn import Specialist
from vibeweights.population11bn import Population
from vibeweights.routing11bt import bind
from vibeweights.sensor11bm import Sensor
from vibeweights.team11bw import Team, encode, solo


class TeamTest(TestCase):
    def setUp(self):
        zeros = tuple(np.zeros(s, np.float32) for s in ((480, 80), 80, (80, 10), 10))
        self.p = Population(Sensor(zeros))
        self.detectors = {}
        for digit, margin, threshold in ((1, 2, 3), (2, 1, .5)):
            g = np.zeros(481, np.float32)
            g[0] = margin
            expert = Sensor((*self.p.base.weights[:3], np.eye(10, dtype=np.float32)[digit]))
            key = self.p.add(Specialist(self.p.base, expert, g))
            self.detectors[key] = bind('bias', solo(self.p, key), np.array([threshold], '<f4').tobytes())
        self.model = self.p.encode()
        self.record = encode(self.model, self.detectors)

    def test_next_eligible_and_exact_boundary(self):
        x = np.zeros((5, 480))
        x[:, 0] = [0, .5, 1, 1.5, 2]
        team = Team(self.record)
        v, owner = team.predict(x)
        np.testing.assert_array_equal(v.argmax(1), [0, 0, 2, 2, 1])
        np.testing.assert_array_equal(owner > 0, [0, 0, 1, 1, 1])
        other, _ = team.predict(x, next_allowed=False)
        np.testing.assert_array_equal(other.argmax(1), [0, 0, 0, 0, 1])
        self.assertEqual(self.record, encode(self.model, dict(reversed(self.detectors.items()))))
        reverse, ids = team.predict(x[::-1])
        np.testing.assert_array_equal(owner, ids[::-1])
        np.testing.assert_array_equal(v, reverse[::-1])

    def test_revision_and_membership(self):
        a, b = self.p.keys
        for rules in ({a:self.detectors[a]}, {a:self.detectors[b], b:self.detectors[a]},
                      {**self.detectors, a:None}, {**self.detectors, 'ghost':b'x'}):
            with self.assertRaises(ValueError):
                encode(self.model, rules)
        # Internally malformed records are refused even with a recomputed envelope.
        for body in (self.record[:-33], self.record[:-32]+b'x', self.record[:8]+self.model):
            with self.assertRaises(ValueError):
                Team(body+sha256(body).digest())
        with self.assertRaises(ValueError):
            Team(self.record[:-1])

    def test_revision_and_clean_process_including_controls(self):
        from team11bw import restart
        founder = Population(self.p.base)
        original = self.p.keys[0]
        updated = Population.decode(self.model)
        old = updated._heads[original]
        updated.forget(original)
        weights = (*old.expert.weights[:3], np.eye(10, dtype=np.float32)[4])
        new = updated.add(Specialist(updated.base, Sensor(weights), old.gate))
        rules = dict(self.detectors)
        rules[new] = rules.pop(original)
        with self.assertRaisesRegex(ValueError, 'unbound'):
            encode(updated.encode(), rules)
        x = np.zeros((3, 480))
        x[:, 0] = [0, 1, 2]
        scores = restart(dict(frozen=founder.encode(), bo=self.model,
                              bias=self.record, team=self.record), x)
        np.testing.assert_array_equal(scores[:, :, :10].argmax(2),
                                      [[0, 0, 0], [0, 1, 1], [0, 2, 1], [0, 0, 1], [0, 2, 1]])
        self.assertEqual(scores[3, 1, 10], 0)
        self.assertNotEqual(scores[4, 1, 10], scores[1, 1, 10])
