"""Timing and held-out comparisons on GL."""
from unittest import TestCase
from unittest.mock import patch

from scripts import adapt11gl as lab
from vibeweights.adapt11gl import Learner
from vibeweights.advice11gf import Card, Model


class Adapt(TestCase):
    def test_actual_lag_and_arm_isolation(self):
        seen, commitments = [], []
        closed, order = Learner.closed, lab.order

        def trace_order(agents, cards, suppliers):
            plans, replies, flags = order(agents, cards, suppliers)
            commitments.append((plans, replies))
            return plans, replies, flags

        def trace_closed(agent, rows):
            at = len(commitments)
            self.assertGreaterEqual(at, 2)
            plans, replies = commitments[at-2]
            self.assertEqual(tuple(r[1] for r in rows), plans[agent.strategy])
            self.assertEqual(tuple(r[2] for r in rows), replies[agent.strategy])
            seen.append((agent.strategy, at))
            return closed(agent, rows)

        prior = Model.fit(lab.gf.calibration())
        saved = prior.counts.copy()
        with patch.object(lab, 'order', trace_order), patch.object(Learner, 'closed', trace_closed):
            row = lab.episode(prior, 1200, True, {})
        self.assertEqual(seen, [(arm, t) for t in range(2, 32) for arm in lab.ARMS])
        self.assertEqual(prior.counts, saved)
        self.assertEqual(row[3]['free'][3], 0)
        self.assertNotEqual(row[3]['fading'], row[3]['frozen'])

    def test_same_total_distinct_application_intervals(self):
        c = Card((1, -1), False, True, 2, 1, True)
        plans = {'fading': (2,), 'frozen': (2,)}
        flags = {'fading': [(False, True)], 'frozen': [(True, False)]}
        self.assertEqual(lab.delta([c], [(True, 6)], plans, flags, 'fading'), (3, 3))
        self.assertEqual(lab.delta([c], [(True, 7)], plans, flags, 'fading'), (4, 3))

    def test_aged_observation_leaves_model_and_does_not_change_prior(self):
        c = Card((1, -1), False, True, 2, 1, True)
        row = (c, 1, -1, False, 8)
        prior = Model()
        agent = Learner('fading', prior)
        agent.closed((row,))
        self.assertTrue(agent.model.counts)
        for _ in range(11):
            agent.closed(())
        self.assertEqual(agent.model.counts, prior.counts)
