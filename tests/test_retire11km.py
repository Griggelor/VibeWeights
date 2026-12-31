"""Small causal streams. No data or fitting from the evaluation panel."""
from dataclasses import FrozenInstanceError, replace
from itertools import permutations, product
from unittest import TestCase

import numpy as np

from vibeweights.retire11km import ARMS, Gate, score


def seal(g, i, revision='A', local=(0,), aided=(1,)):
    d = g.decide(i, revision)
    g.record(i, local, aided if d.check else None)
    return d


def trace(arm, answers, lag=0, change=None):
    g = Gate(arm, 2)
    decisions = []
    for i in range(len(answers)):
        revision = 'A' if change is None or i < change else 'B'
        decisions.append(seal(g, i, revision))
        if i >= lag:
            g.feedback(i - lag, [answers[i - lag]])
    return decisions


class Schedule(TestCase):
    def test_blind_controls_retake_term_only_for_new_revision(self):
        for arm, k in [('local', 0), ('fixed_1', 1), ('fixed_2', 2),
                       ('fixed_4', 4), ('always', 6)]:
            decisions = trace(arm, [1] * 12, change=6)
            self.assertEqual(decisions, trace(arm, [0] * 12, lag=2, change=6))
            self.assertEqual([d.use for d in decisions], ([True] * k + [False] * (6-k)) * 2)
            self.assertTrue(all(d.use == d.check for d in decisions))

    def test_positive_effect_has_no_expiry(self):
        for arm in ('learned', 'doubling'):
            ds = trace(arm, [1] * 1024, lag=2)
            self.assertEqual([d.reason for d in ds[:3]], ['initial_probe', 'waiting', 'waiting'])
            self.assertTrue(all(d.use and d.check for d in ds[3:]))

    def test_no_local_error_no_recheck_and_exact_doubling(self):
        for lag, expected in [(0, [0, 2, 6, 14, 30]), (2, [0, 3, 7, 15, 31])]:
            for arm, steps in [('learned', [0]), ('doubling', expected)]:
                ds = trace(arm, [0] * 32, lag)
                self.assertEqual([d.step for d in ds if d.check], steps)
                self.assertFalse(any(d.use for d in ds))

    def test_error_debt_and_probe_success_reset(self):
        # One initial loss. Two local errors permit a second test which fails.
        # Debt now two. Three *fresh* errors are needed. Success clears debt.
        ds = trace('learned', [0, 1, 1, 0, 1, 1, 1, 1, 0, 1, 1, 1, 1])
        self.assertEqual([d.step for d in ds if d.check and not d.use], [0, 3, 7, 11])
        self.assertEqual([d.step for d in ds if d.use], [8, 12])

    def test_delayed_probe_cannot_count_errors_while_waiting(self):
        ds = trace('learned', [0] + [1] * 10, lag=2)
        self.assertEqual([d.step for d in ds if d.check], [0, 7, 10])
        self.assertEqual([d.step for d in ds if d.use], [10])

    def test_billed_gain_and_zero_boundary(self):
        # One correction with no losses pays for at most 63 additional decisions.
        for n in (63, 64, 65):
            g = Gate('learned', 2)
            seal(g, 0, 'A', [0] * n, [1] + [0] * (n-1))
            g.feedback(0, [1] + [0] * (n-1))
            self.assertEqual(seal(g, 1).use, n == 63)

    def test_gain_decays_even_without_changed_predictions(self):
        g = Gate('learned', 2)
        seal(g, 0)
        g.feedback(0, [1])  # gain 63 -> 30 -> 14 -> 6 -> 2 -> 0
        for i in range(1, 6):
            self.assertTrue(seal(g, i, aided=[0]).use)
            g.feedback(i, [0])
        self.assertFalse(seal(g, 6).use)

    def test_no_decision_depends_on_unseen_answers(self):
        for arm in ('learned', 'doubling'):
            for lag in (0, 2):
                prefixes = {}
                for ys in product((0, 1), repeat=7):
                    for d in trace(arm, ys, lag):
                        key = d.step, ys[:max(0, d.step-lag)]
                        self.assertEqual(prefixes.setdefault(key, d), d)

    def test_revision_and_withdrawal_invalidate_old_and_buffered_feedback(self):
        for arm in ARMS:
            g = Gate(arm, 2)
            seal(g, 0)
            g.feedback(0, [1])
            seal(g, 1)
            seal(g, 2)
            g.feedback(1, [1])
            fresh = seal(g, 3, 'B')
            self.assertEqual(replace(fresh, step=0), seal(Gate(arm, 2), 0, 'B'))
            g.feedback(2, [1])
            if arm in ('learned', 'doubling'):
                self.assertEqual(seal(g, 4, 'B').reason, 'waiting')
            else:
                seal(g, 4, 'B')
            self.assertFalse(seal(g, 5, None).check)
            g.feedback(3, [1])
            g.feedback(4, [1])
            g.feedback(5, [0])
            self.assertFalse(seal(g, 6, None).use)
            for stale in ('A', 'B'):
                with self.assertRaises(ValueError):
                    g.decide(7, stale)
            self.assertEqual(replace(seal(g, 7, 'C'), step=0), seal(Gate(arm, 2), 0, 'C'))

    def test_stale_use_cannot_revive_retired_phase(self):
        g = Gate('learned', 2)
        seal(g, 0)
        g.feedback(0, [1])
        self.assertTrue(seal(g, 1).use)
        self.assertTrue(seal(g, 2).use)
        g.feedback(1, [0])
        self.assertFalse(seal(g, 3).check)
        g.feedback(2, [1])
        self.assertFalse(seal(g, 4).check)
        g.feedback(4, [1])
        g.feedback(3, [1])
        self.assertEqual(seal(g, 5).reason, 'error_probe')

    def test_permutation_of_callbacks_in_one_delivery_group(self):
        for order in permutations((1, 2, 3)):
            g = Gate('learned', 2)
            seal(g, 0)
            g.feedback(0, [1])
            for i in range(1, 4):
                seal(g, i)
            for i in order:
                g.feedback(i, [int(i != 1)])
            self.assertEqual(seal(g, 4).reason, 'retired')

    def test_late_older_verdict_cannot_overwrite_newer_verdict(self):
        g = Gate('learned', 2)
        seal(g, 0)
        g.feedback(0, [1])
        seal(g, 1)
        seal(g, 2)
        g.feedback(2, [1])
        self.assertTrue(seal(g, 3).use)
        g.feedback(1, [0])
        self.assertTrue(seal(g, 4).use)


class Protocol(TestCase):
    def test_probe_counts_but_does_not_change_served_answer(self):
        a, b, y = [0, 0, 0, 0, 2], [1, 1, 1, 1, 2], [1, 1, 0, 2, 2]
        for arm, expected in [
            ('always', (5, 3, 2, 1, 0, 0, 5, 0, 5)),
            ('learned', (5, 2, 0, 0, 2, 1, 5, 5, 0)),
            ('local', (5, 2, 0, 0, 2, 1, 0, 0, 0))]:
            g = Gate(arm, 3)
            d = seal(g, 0, 'A', a, b)
            fields = ('n', 'correct', 'repairs', 'harms', 'missed', 'avoided',
                      'checks', 'probes', 'uses')
            self.assertEqual(score(d, a, b, y), dict(zip(fields, expected, strict=True)))
            drop = seal(g, 1, None, a)
            self.assertEqual(score(drop, a, None, y),
                             dict(zip(fields, (5, 2, 0, 0, 0, 0, 0, 0, 0), strict=True)))
            with self.assertRaises(ValueError):
                score(drop, a, b, y)
            with self.assertRaises(ValueError):
                score(d, a, None, y)

    def test_external_audit_is_blind_to_controller(self):
        g = Gate('learned', 2)
        d = seal(g, 0)
        self.assertEqual(score(d, [0], [1], [1])['missed'], 1)
        self.assertEqual(seal(g, 1).reason, 'waiting')

    def test_order_and_class_names_irrelevant(self):
        def run(perm, mapping):
            g = Gate('learned', 3)
            out = []
            for i, labels in enumerate(([1, 2, 2], [0, 1, 2], [1, 2, 2], [1, 2, 2])):
                a, b, y = ([mapping[z[k]] for k in perm]
                           for z in ([0, 1, 2], [1, 2, 0], labels))
                d = seal(g, i, 'A', a, b)
                out.append((d, score(d, a, b, y)))
                g.feedback(i, y)
            return out
        base = run(range(3), range(3))
        for perm in permutations(range(3)):
            for mapping in permutations(range(3)):
                self.assertEqual(run(perm, mapping), base)

    def test_frozen_prediction_and_decision_snapshots(self):
        g = Gate('learned', 2)
        a, b = [0], np.array([1], dtype=np.uint32)
        d = seal(g, 0, 'A', a, b)
        with self.assertRaises(FrozenInstanceError):
            d.use = True
        a[0], b[0] = 1, 0
        y = np.array([1], dtype=np.int32)
        g.feedback(0, y)
        y[:] = 0
        self.assertTrue(seal(g, 1).use)

    def test_bad_labels_reject_atomically_at_each_boundary(self):
        g = Gate('learned', 2)
        d = g.decide(0, 'A')
        bad = [[], [-1], [2], [True], [False, 1], [1.0], None, [[0]], '0', {0},
               np.array([True]), np.array([2.0]), np.array(0), np.array([[0]]),
               [np.timedelta64(0)], np.ma.array([1], mask=True)]
        for x in bad:
            with self.assertRaises(ValueError):
                g.record(0, x, [1])
            with self.assertRaises(ValueError):
                g.record(0, [0], x)
            with self.assertRaises(ValueError):
                score(d, [0], [1], x)
        with self.assertRaises(ValueError):
            g.record(0, [0], [0, 1])
        g.record(0, [0], [1])
        for x in bad + [[1, 0]]:
            with self.assertRaises(ValueError):
                g.feedback(0, x)
        g.feedback(0, [1])
        self.assertTrue(seal(g, 1).use)

    def test_out_of_sequence_and_double_delivery(self):
        g = Gate('learned', 2)
        for i in (False, 0.0, -1, 1, 2):
            with self.assertRaises(ValueError):
                g.decide(i, 'A')
        g.decide(0, 'A')
        for action in (lambda: g.decide(1, 'A'), lambda: g.feedback(0, [1]),
                       lambda: g.record(0, [0]), lambda: g.record(1, [0], [1])):
            with self.assertRaises(ValueError):
                action()
        g.record(0, [0], [1])
        with self.assertRaises(ValueError):
            g.record(0, [0], [1])
        g.decide(1, 'A')
        with self.assertRaises(ValueError):
            g.record(1, [0], [1])
        g.feedback(0, [1])
        for i in (0, 1, True):
            with self.assertRaises(ValueError):
                g.feedback(i, [0])
        g.record(1, [0])
        self.assertTrue(seal(g, 2).use)

    def test_invalid_identity_and_configuration(self):
        for arm, n in [('unknown', 2), ('always', 1), ('local', True), ('local', 2.0)]:
            with self.assertRaises(ValueError):
                Gate(arm, n)
        g = Gate('learned', 2)
        for key in ('', ' ', ' A', 'A\n', 1, False, [], b'A'):
            with self.assertRaises(ValueError):
                g.decide(0, key)
        self.assertEqual(seal(g, 0).reason, 'initial_probe')
