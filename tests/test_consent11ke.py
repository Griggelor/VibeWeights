"""KE boundary cases and end-to-end reconstruction without project-trained references."""
import json
from pathlib import Path
import runpy
import unittest

import numpy as np

import consent11ke as runner
from vibeweights import portable11jg as wire, experts11jg as jg, consent11ke as ke

REF = runpy.run_path(str(Path(__file__).resolve().parents[1]/
                         'docs/evidence/pt11/utility11jy/verify_ke.py'))
TASKS = tuple([(0, 1 << k) for k in range(1, 10)]+[(1, 4)])


def offer(vote, tasks=TASKS):
    values = np.zeros((10, 2), int)
    values[tasks.index((0, 4)), 1] = vote
    return wire.encode(b'JG1A', 1, tasks, values)


def own(gap):
    bank = np.zeros((10, 2), int)
    bank[:3, 1] = [8, 8, 8-gap]
    return bank


class Consent(unittest.TestCase):
    def setUp(self):
        self.x = np.array([[0]])
        self.yes = (offer(-3), offer(-1))

    def test_exact_threshold_boundaries(self):
        for gap, expected in [(0, [2, 2, 2]), (1, [2, 2, 2]), (2, [2, 2, 0]),
                              (3, [0, 2, 0]), (4, [0, 2, 0]), (5, [0, 0, 0])]:
            result = ke.options(ke.encode(own(gap), self.yes, (0, 1)), self.x)[0]
            self.assertEqual(result[4:9].tolist(), expected+[2, 0])
            self.assertEqual(result[9:14].tolist(), expected+[2, 0])

    def test_zero_span_and_inverted_challenger_zero(self):
        packet = ke.encode(np.zeros((10, 2), int), self.yes, (2, 2))
        self.assertEqual(ke.apply(packet, self.x)[0, 4], 2)
        values = np.zeros((10, 2), int)
        values[2, 1], values[1, 1] = 8, 7
        offers = (offer(0), offer(0))
        result = ke.apply(ke.encode(values, offers, (3, 0)), self.x)
        self.assertEqual(result[0, :5].tolist(), [2, 1, 0, 0, 0])

    def test_opposing_sources_allow_fused_switch_but_veto_consent(self):
        result = ke.apply(ke.encode(own(2), (offer(-3), offer(1)), (0, 0)), self.x)
        self.assertEqual(result[0].tolist(), [0, 0, 2, 2, 0, 2, 2, 0, 0, 2])

    def test_single_slot_cannot_supply_two_opinions(self):
        result = ke.apply(ke.encode(own(1), self.yes[:1], (3, 3)), self.x)
        self.assertEqual(result[0, 1:6].tolist(), [0, 2, 2, 0, 2])

    def test_unordered_donors_and_missing_pair(self):
        both = ke.apply(ke.encode(own(2), self.yes, (0, 1)), self.x)
        other = ke.apply(ke.encode(own(2), self.yes[::-1], (0, 1)), self.x)
        np.testing.assert_array_equal(both, other)
        tasks = ((2, 8), (2, 16))+TASKS[2:]
        a = wire.encode(b'JG1A', 1, tasks, -np.ones((10, 2), int))
        no_duel = ke.apply(ke.encode(own(2), (a, a), (3, 3)), self.x)
        self.assertEqual(no_duel[0, :3].tolist(), [0, 0, 0])

    def test_wrong_tasks_corrupted_packet_and_option_type(self):
        with self.assertRaises(ValueError):
            ke.encode(own(1), (offer(2), offer(3, TASKS[::-1])), (0, 1))
        for bad in ((-1, 1), (5, 0), (False, 1), [1, 1], (1,)):
            with self.assertRaises(ValueError):
                ke.encode(own(1), self.yes, bad)
        with self.assertRaises(ValueError):
            ke.apply(ke.encode(own(1), self.yes, (0, 1))[:-1], self.x)
        with self.assertRaises(ValueError):
            ke.apply(wire.encode(b'JG1D', 1, TASKS, np.zeros((20, 2), int)), self.x)

    def test_commit_before_labels_and_tie_priority(self):
        receiver = jg.Receiver(wire.encode(b'JG1Q', 1, TASKS), self.yes)
        x = np.zeros((60, 1), int)
        values = own(3)
        seen = []

        def observe(commitment):
            seen.append(commitment)
            self.assertEqual(len(commitment), 64)
            return np.full(60, 2)

        rule, evidence = runner.calibrate(values, receiver, x, observe)
        self.assertEqual(seen, [evidence['commitment']])
        self.assertEqual(rule, (1, 1))
        self.assertEqual(evidence['hits'][0], [0, 60, 0, 60, 0])
        tied, _ = runner.calibrate(values, receiver, x, lambda _: np.full(60, 9))
        self.assertEqual(tied, (0, 0))
        with self.assertRaises(ValueError):
            runner.calibrate(values, receiver, x, lambda _: np.full(59, 2))

    def test_panel_boundaries(self):
        y = np.tile(np.arange(10), 1002)
        x = np.arange(len(y))[:, None]
        _, _, _, images, _ = runner.panel(('test', x, y, x, y))
        self.assertEqual(images[:, 0].tolist(), list(range(9000, 10000)))
        with self.assertRaises(ValueError):
            runner.panel(('test', x, y, x[:9999], y[:9999]))

    def test_isolated_deployments_and_evidence_mutations(self):
        x = np.random.default_rng(42).integers(0, 100, (860, 9))
        args = (100, x[:830], np.repeat(np.arange(10), 83), x[830:], np.arange(30)%10)
        actual = json.loads(json.dumps(runner.school(*args)))
        expected = REF['rebuild'](*args)
        compare = REF['G']['compare']
        compare(actual, expected, 'synthetic')
        for target, key in [(actual, 'cost'), (actual['fit'], 'selected'), (actual['fit'], 'commitment'),
                            (actual['after']['arms']['candidate'], 'saved'), (actual['refit'], 'hits'),
                            (actual['single'], 'head'), (actual['none'], 'trace')]:
            prior, target[key] = target[key], False
            with self.assertRaisesRegex(ValueError, key):
                compare(actual, expected, 'changed')
            target[key] = prior
        compare(actual, expected, 'restored')
