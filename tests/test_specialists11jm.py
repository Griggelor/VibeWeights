"""Small counterexamples for adaptive orders and reversible pruning."""
import json
from pathlib import Path
import runpy
import unittest

import numpy as np

import specialists11jm as runner
from vibeweights import experts11jg as jg, portable11jg as wire
from vibeweights.specialists11jm import orders, Trial

VERIFY = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/transfer11ji/verify_jm.py'


class Orders(unittest.TestCase):
    def test_silence_with_perfect_answers(self):
        requests = orders(np.eye(10, dtype=int))
        for key in ('sparse', 'matched'):
            self.assertEqual(requests[key], ())
        self.assertEqual(len(requests['ranked']), 10)

    def test_both_directions_and_exact_half(self):
        c = np.eye(10, dtype=int)*999
        c[8, 3], c[3, 8], c[4, 0], c[5, 6] = 4, 1, 3, 2
        self.assertEqual(orders(c)['sparse'], ((3, 256),))
        c[5, 6] += 1
        self.assertEqual(orders(c)['sparse'], ((3, 256), (0, 16)))
        self.assertEqual(orders(c)['matched'], ((0, 2), (1, 4)))

    def test_ten_cost_cap_and_transposition(self):
        c = np.ones((10, 10), dtype=int)
        self.assertEqual(orders(c)['sparse'], orders(c)['all45'][:10])
        c[4, 8] += 9
        self.assertEqual(orders(c), orders(c.T))

    def test_invalid_errors(self):
        for matrix in [np.eye(9), -np.eye(10, dtype=int), np.ones((10, 10), dtype=bool)]:
            with self.assertRaises(ValueError):
                orders(matrix)


class Select(unittest.TestCase):
    def setUp(self):
        self.own = np.zeros((10, 2), dtype=int)
        self.own[2:4] = [2, -1]
        self.tasks = ((0, 2), (1, 1), (2, 8), (4, 32))
        self.query = wire.encode(b'JG1Q', 1, self.tasks)
        rows = np.array([[0, -2], [0, 2], [0, -2], [0, 2]])
        self.a = wire.encode(b'JG1A', 1, self.tasks, rows)
        self.b = wire.encode(b'JG1A', 1, self.tasks, -rows//2)
        self.receiver = jg.Receiver(self.query, (self.a, self.b))

    def trial(self, images=(0, 1), receiver=None):
        return Trial.predict(receiver or self.receiver, self.own, np.array(images)[:, None])

    def kept(self, trial, targets, policy='guard'):
        return wire.decode(trial.revise(self.own, np.array(targets), policy), b'JG1D')[1]

    def test_zero_total_still_keeps_positive_pair(self):
        trial = self.trial()
        self.assertEqual(self.kept(trial, [1, 2]), self.tasks[:2])
        self.assertEqual(self.kept(trial, [1, 2], 'global'), ())
        self.assertEqual(self.kept(trial, [1, 2], 'all'), self.tasks)

    def test_pool_supports_unseen_without_reviving_loser(self):
        trial = self.trial((0, 1, 1))
        self.assertEqual(self.kept(trial, [0, 3, 3]), self.tasks[2:])
        self.assertEqual(self.kept(trial, [0, 3, 3], 'global'), self.tasks)

    def test_unreachable_and_harmful_votes_abstain(self):
        self.assertEqual(self.kept(self.trial(), [9, 8]), ())
        self.assertEqual(self.kept(self.trial(), [0, 2]), ())

    def test_withdrawal_changes_selection_and_preserves_history(self):
        prior = self.trial()
        revised = self.trial(receiver=self.receiver.without(0))
        self.assertEqual(self.kept(revised, [1, 3]), ())
        self.assertEqual(self.kept(prior, [1, 3]), self.tasks)
        self.assertNotEqual(prior.trace, revised.trace)

    def test_no_order_no_vote_after_revision(self):
        trial = Trial.predict(None, self.own, np.ones((2, 1), int))
        revised = self.own+2
        self.assertEqual(trial.revise(revised, np.arange(2), 'guard'),
                         wire.encode(b'JG1D', 1, (), revised))

    def test_reject_bad_feedback_or_damaged_route(self):
        trial = self.trial()
        for targets in [[0], [-1, 0], [1, 10], [0., 1.], [True, False]]:
            with self.assertRaises(ValueError):
                self.kept(trial, targets)
        with self.assertRaises(ValueError):
            self.kept(trial, [1, 2], 'future')
        for broken in (trial.trace[:-1], bytes(10), b'', bytes([0, 1, 1, 2, 1])*2):
            with self.assertRaises(ValueError):
                self.kept(Trial(trial.packet, broken), [0, 1])

    def test_reject_foreign_route_before_revision(self):
        packet = wire.encode(b'JG1D', 1, ((0, 2),), np.zeros((11, 2), int))
        for forged in (bytes([2, 3, 1, 1, 3]), bytes([0, 1, 1, 1, 1])):
            with self.assertRaises(ValueError):
                Trial(packet, forged)

    def test_no_triplet_pruning(self):
        packet = wire.encode(b'JG1D', 1, ((0, 6),), np.zeros((11, 2), int))
        trial = Trial(packet, np.zeros((2, 1), int))
        with self.assertRaisesRegex(ValueError, 'binary duties'):
            self.kept(trial, [0, 1])


class Integration(unittest.TestCase):
    def test_full_school_and_mutations(self):
        source = runpy.run_path(str(VERIFY))
        x = np.random.default_rng(42).integers(0, 10, (850, 10))
        args = (27700, x[:830], np.repeat(np.arange(10), 83), x[830:], np.arange(20)%10)
        actual = json.loads(json.dumps(runner.school(*args)))
        expected = source['rebuild'](*args)
        compare = source['REF']['compare']
        compare(actual, expected, 'school')
        arm = actual['arms']['sparse']
        condition = arm['conditions']['clean']
        for target, key, wrong in [(arm, 'tasks', []), (condition, 'transfer', 0),
                                   (condition['guard']['after'], 'trace', '0'*64),
                                   (condition['guard']['single'], 'head', '1'*64),
                                   (condition['all']['after'], 'loss', False),
                                   (condition, 'none', '2'*64)]:
            old, target[key] = target[key], wrong
            with self.assertRaisesRegex(ValueError, key):
                compare(actual, expected, 'mutation')
            target[key] = old
        compare(actual, expected, 'restored')
