"""Price and information boundaries for incremental purchases."""
import json
from pathlib import Path
import runpy
import unittest

import numpy as np

import purchase11jr as runner
from vibeweights import portable11jg as wire
from vibeweights.purchase11jr import buy, purchase, rankings, replace_local


class Purchase(unittest.TestCase):
    def setUp(self):
        self.own = np.zeros((10, 2), int)
        self.x = np.zeros((3, 1), int)
        self.orders = rankings(144, np.zeros((10, 10), int))
        self.ranked = self.orders['ranked']
        self.logs = []

    def supplier(self, query):
        dim, duties, _ = wire.decode(query, b'JG1Q')
        self.logs.append(duties)
        packet = wire.encode(b'JG1A', dim, duties, np.array([[0, -2]]*len(duties)))
        return packet, packet

    def test_orders_distinct_and_specific(self):
        for key in ('cycle', 'random'):
            self.assertCountEqual(self.orders[key], self.ranked)
        self.assertNotEqual(self.orders['random'], rankings(145, np.eye(10, dtype=int))['random'])
        c = np.eye(10, dtype=int)*500
        c[5, 6], c[9, 2], c[2, 9] = 9, 7, 3
        self.assertEqual(rankings(144, c)['ranked'][:2], ((2, 512), (5, 64)))

    def test_stop_at_first_loss_without_future_queries(self):
        def stop(query):
            if self.logs:
                self.fail('queried after stop')
            return self.supplier(query)

        def targets(answers):
            self.assertEqual(answers, bytes([1, 1, 1]))
            self.assertEqual(self.logs, [self.ranked[:1]])
            return np.zeros(3, int)

        _, steps = purchase(self.own, self.ranked, self.x, targets, stop, 'adaptive')
        self.assertEqual([s['delta'] for s in steps], [-3])
        self.assertEqual(steps[0]['bytes'], 2*(43+51))

    def test_strict_stops_on_second_unchanged_purchase(self):
        packet, history = purchase(self.own, self.ranked, self.x, lambda _: np.ones(3, int),
                                   self.supplier, 'strict')
        self.assertEqual([e['delta'] for e in history], [3, 0])
        self.assertEqual(self.logs, [self.ranked[:1], self.ranked[1:3]])
        self.assertEqual(wire.decode(packet, b'JG1D')[1], self.ranked[:3])

    def test_neutral_continues_and_pays_each_header(self):
        feedback = lambda _: np.ones(3, int)
        packet, history = purchase(self.own, self.ranked, self.x, feedback, self.supplier, 'adaptive')
        self.assertEqual([len(duties) for duties in self.logs], [1, 2, 2, 5, 10, 25])
        self.assertEqual(sum(self.logs, ()), self.ranked)
        single, cost = purchase(self.own, self.ranked, self.x, feedback, self.supplier, 'once')
        self.assertEqual(single, packet)
        self.assertEqual(sum(h['bytes'] for h in history)-cost[0]['bytes'], 800)

    def test_no_order_no_feedback_no_cost(self):
        packet, steps = purchase(self.own, (), self.x, self.fail, self.fail, 'once')
        self.assertEqual(steps, [])
        updated = self.own+3
        self.assertEqual(replace_local(packet, updated), wire.encode(b'JG1D', 1, (), updated))

    def test_repeated_missing_and_changed_orders(self):
        empty = wire.encode(b'JG1D', 1, (), self.own)
        packet, _ = buy(empty, self.ranked[:1], self.supplier)
        with self.assertRaises(ValueError):
            buy(packet, self.ranked[:2], self.fail)
        with self.assertRaises(ValueError):
            buy(empty, self.ranked[:1], lambda q: self.supplier(q)[:1])
        with self.assertRaises(ValueError):
            purchase(self.own, self.ranked[:-1], self.x, self.fail, self.fail, 'adaptive')
        with self.assertRaises(ValueError):
            purchase(self.own, self.ranked, self.x, self.fail, self.fail, 'oracle')

    def test_incomplete_feedback(self):
        with self.assertRaises(ValueError):
            purchase(self.own, self.ranked, self.x, lambda _: np.array([1]), self.supplier, 'strict')
        self.assertEqual(len(self.logs), 1)


class Reconstruction(unittest.TestCase):
    def test_synthetic_school_and_evidence_mutations(self):
        folder = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/transfer11ji'
        ref = runpy.run_path(str(folder/'verify_jr.py'))
        x = np.random.default_rng(42).integers(0, 100, (860, 9))
        args = (100, x[:830], np.repeat(np.arange(10), 83), x[830:], np.arange(30)%10)
        actual = json.loads(json.dumps(runner.school(*args)))
        expected = ref['rebuild'](*args)
        compare = ref['REF']['compare']
        compare(actual, expected, 'synthetic')
        arm = actual['arms']['adaptive']
        for target, key in [(arm, 'count'), (arm, 'cost'), (arm['steps'][0], 'bytes'),
                            (arm['steps'][0], 'route'), (arm['after'], 'trace')]:
            prior, target[key] = target[key], False
            with self.assertRaisesRegex(ValueError, key):
                compare(actual, expected, 'wrong')
            target[key] = prior
        compare(actual, expected, 'restored')
