"""Synthetic lessons for the reserved controls, replay and private head choice."""
from itertools import combinations
import json
import unittest
from unittest.mock import patch

import numpy as np

from vibeweights import growth12 as g
from vibeweights.inquiry12 import Inquiry, gains
from vibeweights.paths12 import FEATURES
from vibeweights.sprout12 import Growth


POINTS = tuple(f'{(11 + 29*i) % 64:06b}' for i in range(40))
TEACH, EXTRA = POINTS[:24], POINTS[24:]
PARAMS = tuple(int(feature == 'pool') for feature in FEATURES)
HOSTS = tuple(tuple(int(x[i]) for x in TEACH) for i in (0, 3, 5))


def lesson(streams=HOSTS, **options):
    return Inquiry(TEACH, EXTRA, streams, PARAMS, **options)


def rule(x):
    return int((x[0] == x[2]) != (x[4] == x[5]))


def advance(model, count, label=rule):
    for _ in range(count):
        ticket, x = model.issue()
        model.reply(ticket, label(x))
    return tuple(x for _, x, _, _ in model.history)


def predict(head, x):
    signs = [2*int(b)-1 for b in x]
    if head['kind'] == 'hidden':
        signs += [a*b for a, b in combinations(signs, 2)]
    return int(head['bias'] + sum(a*b for a, b in zip(signs, head['weights'], strict=True)) > 1e-10)


def replay(history, streams):
    # Reuse the pre-existing learner with the recorded questions, bypassing
    # its own planner. No inquiry checkpoint, cache or routing code involved.
    model = Growth(TEACH, EXTRA, streams, PARAMS)
    model._events = [(POINTS.index(x), y, 1) for _, x, y, _ in history]
    return model.contest().head


class InquiryTest(unittest.TestCase):
    def assert_replay(self, model, controls=4):
        history = model.history
        result = model.result()
        for i, (head, streams) in enumerate(((result.local, ()), (result.challenger, HOSTS))):
            frozen = replay(history[:-controls], streams)
            mistakes = sum(predict(frozen, x) != y for _, x, y, _ in history[-controls:])
            self.assertEqual(result.frozen[i], frozen)
            self.assertEqual(result.losses[i], mistakes)
            self.assertEqual(head, replay(history, streams))
        return result

    def test_gain_against_enumerated_splits(self):
        # Literal population with unequal multiplicities and a constant column.
        votes = np.array([[0,1,1,1], [1,1,0,1], [1,0,1,1], [0,0,1,1]], float)
        mass = np.array([3,5,1,2])
        population = np.repeat(votes, mass, axis=0)
        expected = []
        for column in population.T:
            remaining = 0.
            for bit in (0, 1):
                group = population[column == bit]
                if len(group):
                    remaining += len(group) * group.var(axis=0).sum()
            expected.append(population.var(axis=0).sum() - remaining / len(column))
        np.testing.assert_allclose(gains(votes, mass), expected, atol=1e-14)
        self.assertEqual(gains(votes, mass)[-1], 0.)

    def test_strict_gate_and_refit(self):
        # All three fixtures distinguish the final heads and both refits.
        for seed, bits, losses, winner in (
                (0, '1111000101', (2, 2), 'local'),
                (28, '0010000110', (1, 2), 'local'),
                (43, '0110010001', (2, 1), 'challenger')):
            with self.subTest(seed=seed):
                model = lesson(seed=seed, budget=10, controls=2)
                for bit in bits:
                    preview = model.preview()
                    self.assertEqual(preview, model.preview())
                    ticket, x = model.issue()
                    self.assertEqual(preview[0], x)
                    model.reply(ticket, int(bit))
                result = self.assert_replay(model, 2)
                self.assertEqual(result.losses, losses)
                self.assertNotEqual(result.local, result.challenger)
                self.assertNotEqual(result.local, result.frozen[0])
                self.assertNotEqual(result.challenger, result.frozen[1])
                self.assertEqual(result.head, getattr(result, winner))

    def test_questions_and_local_head_ignore_host_streams(self):
        full, solo = lesson(iter(HOSTS)), lesson(())
        points = advance(full, 24)
        self.assertEqual(points, advance(solo, 24))
        self.assertEqual(len(set(points)), 24)
        self.assertTrue(set(points) <= set(POINTS))
        self.assertIsNone(full.issue())
        self.assertEqual(full.result().local, solo.result().local)
        self.assertEqual(solo.result().challenger, solo.result().local)
        self.assertEqual(len({t for t, *_ in full.history}), 24)

    def test_reservation_precedes_adaptive_questions(self):
        def run(seed, target):
            return advance(lesson(seed=seed, budget=13, controls=3), 13, target)
        a = run(1, rule)
        b = run(1, lambda x: int(x[0]))
        self.assertNotEqual(a[:-3], b[:-3])
        self.assertEqual(a[-3:], b[-3:])
        self.assertNotEqual(set(a[-3:]), set(run(2, rule)[-3:]))
        self.assertEqual(len(set(a)), 13)

    def test_pending_restart_and_atomic_rejections(self):
        model = lesson()
        advance(model, 23)
        with self.assertRaises(ValueError):
            model.result()
        ticket, x = model.issue()
        raw = model.dump()
        foreign, _ = lesson().issue()
        with patch('vibeweights.choice12._support', side_effect=AssertionError):
            restored = Inquiry.load(raw, TEACH, EXTRA, PARAMS)
            self.assertEqual(restored.history, model.history)
            self.assertEqual(restored.history[-1], (ticket, x, None, 0))
            with self.assertRaises(ValueError):
                restored.issue()
            with self.assertRaises(ValueError):
                restored.result()
            for key, y, rev in ((foreign, 1, 1), (ticket, True, 1), (ticket, 2, 1),
                                (ticket, 0, True), (ticket, 1, 2), (ticket, 0, 0)):
                with self.assertRaises(ValueError):
                    restored.reply(key, y, revision=rev)
                self.assertEqual(raw, restored.dump())
            restored.reply(ticket, rule(x))
            model.reply(ticket, rule(x))
            self.assertEqual(restored.result(), model.result())
            self.assertIsNone(restored.issue())

    def test_revision_and_snapshot_isolation(self):
        model = lesson()
        advance(model, 24)
        original = model.result()
        for head in (model.result().local, model.result().challenger, model.result().head):
            head['weights'].clear()
        self.assertEqual(original, model.result())
        for pos in (2, 21):
            ticket, x, y, _ = model.history[pos]
            raw = model.dump()
            for bit, rev in ((1-y, 1), (y, 2), (1-y, 3)):
                with self.assertRaises(ValueError):
                    model.reply(ticket, bit, revision=rev)
                self.assertEqual(raw, model.dump())
            model.reply(ticket, 1-y, revision=2)
            self.assertNotEqual(original, self.assert_replay(model))
            model = Inquiry.load(model.dump(), TEACH, EXTRA, PARAMS)
            self.assertEqual(model.history[pos], (ticket, x, 1-y, 2))
            model.reply(ticket, y, revision=3)
            self.assertEqual(original, model.result())

    def test_reject_inconsistent_journal_even_with_valid_checksums(self):
        model = lesson(budget=8, controls=2)
        advance(model, 8)
        for i, j in ((0, 6), (6, 7), (0, None)):
            body = json.loads(model.dump())['body']
            local = body['local']
            events = local['body']['events']
            if j is None:
                events[i][1:] = [None, 0]
            else:
                events[i], events[j] = events[j], events[i]
            local['checksum'] = g.digest(local['body'])
            raw = g.encode(dict(body=body, checksum=g.digest(body)))
            with self.assertRaises(ValueError):
                Inquiry.load(raw, TEACH, EXTRA, PARAMS, budget=8, controls=2)

    def test_config_and_checkpoint_binding(self):
        for options in (dict(seed=True), dict(controls=0), dict(controls=24),
                        dict(budget=41), dict(budget=12.0), dict(controls=True)):
            with self.subTest(options=options), self.assertRaises(ValueError):
                lesson(**options)
        raw = lesson().dump()
        for options in (dict(seed=64), dict(budget=23), dict(controls=5)):
            with self.assertRaises(ValueError):
                Inquiry.load(raw, TEACH, EXTRA, PARAMS, **options)
        with self.assertRaises(ValueError):
            Inquiry.load(raw, TEACH[::-1], EXTRA, PARAMS)
        with self.assertRaises(ValueError):
            Inquiry.load(raw, TEACH, EXTRA, PARAMS[::-1])
        with self.assertRaises(ValueError):
            Inquiry.load(raw[:-1], TEACH, EXTRA, PARAMS)
