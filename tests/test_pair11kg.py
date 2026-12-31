"""Independent decision tables and a small two-class re-fit for PT11KG."""
from itertools import product
from math import isqrt
from random import Random
import unittest

import numpy as np

from vibeweights import outcome11kd as kd, pair11kg as lab


ARMS = ('kg', 'kg2', 'kg4', 'raw', 'same', 'separate', 'early')
PAIRS = list(product(range(5), repeat=2))


def blank():
    return [[0, 0, 0, 0] for _ in range(25)]


def reference(effects, order):
    # Enumerate in canonical tie order first. Stable maximization uses only
    # objective and damage. ceil(sqrt(t)) == 1+isqrt(t-1) when t is positive.
    pairs = sorted(PAIRS, key=lambda p: (sum(p), p[order[0]], p[order[1]]))

    def best(method, candidates):
        table = {}
        for pair in candidates:
            entry = effects[PAIRS.index(pair)]
            gain, harm = entry[2:] if method == 'early' else entry[:2]
            penalty = 0 if method == 'raw' or gain+harm == 0 else isqrt(gain+harm-1)+1
            value = gain-{'kg2': 2, 'kg4': 4}.get(method, 1)*harm-penalty
            if value > 0:
                table[pair] = (value, -harm)
        return list(max(table, key=table.get, default=(0, 0)))

    result = {k: best(k, pairs) for k in ('kg', 'kg2', 'kg4', 'raw', 'early')}
    result['same'] = best('same', [p for p in pairs if p[0] == p[1]])
    result['separate'] = [best('kg', [p for p in pairs if p[1-i] == 0])[i] for i in [0, 1]]
    return result


class Selection(unittest.TestCase):
    def test_strictly_positive_surplus_and_no_evidence(self):
        zero = {k: [0, 0] for k in ARMS}
        self.assertEqual(lab.select(blank(), [0, 1]), zero)
        for gain in (1, 2):
            rows = blank()
            rows[7] = [gain, 0, gain, 0]
            self.assertEqual(lab.select(rows, [1, 0]), dict(zero, raw=[1, 2]))
        rows[7] = [3, 0, 2, 0]
        self.assertEqual(lab.select(rows, [0, 1])['kg'], [1, 2])
        self.assertEqual(lab.select(rows, [0, 1])['early'], [0, 0])

    def test_huge_integer_just_above_square(self):
        root = 10**30
        changes, difference = root**2+1, root+1
        g, h = (changes+difference)//2, (changes-difference)//2
        rows = blank()
        rows[24] = [g, h, 0, 0]
        self.assertEqual(lab.select(rows, [1, 0])['kg'], [0, 0])
        rows[24] = [g+1, h-1, 0, 0]
        self.assertEqual(lab.select(rows, [1, 0])['kg'], [4, 4])

    def test_priority_damage_then_index_sum_then_canonical_order(self):
        rows = blank()
        rows[1] = [11, 1, 0, 0]   # 11-1-4 = 6
        rows[24] = [9, 0, 0, 0]  # 9-0-3 = 6
        self.assertEqual(lab.select(rows, [0, 1])['kg'], [4, 4])
        rows[13] = rows[17] = [9, 0, 0, 0]
        self.assertEqual(lab.select(rows, [0, 1])['kg'], [2, 3])
        self.assertEqual(lab.select(rows, [1, 0])['kg'], [3, 2])

    def test_joint_effect_can_reverse_separate_decisions(self):
        rows = blank()
        rows[10] = [7, 0, 0, 0]
        rows[3] = [5, 0, 4, 0]
        rows[13] = [0, 10, 0, 4]
        rows[24] = [8, 0, 0, 0]
        rows[21] = [20, 6, 1, 6]
        result = lab.select(rows, [0, 1])
        self.assertEqual(result, dict(kg=[4, 1], kg2=[4, 4], kg4=[4, 4], raw=[4, 1],
                                      same=[4, 4], separate=[2, 3], early=[0, 3]))

    def test_price_applies_only_to_damage_not_confidence_penalty(self):
        rows = blank()
        # At price four, 13-8-ceil(sqrt(15)) = 1. Weighting damage inside
        # the root would make the candidate incorrectly abstain.
        rows[6] = [13, 2, 0, 0]
        self.assertEqual(lab.select(rows, [1, 0])['kg4'], [1, 1])

    def test_random_tables_and_exchange_of_source_axes(self):
        rng = Random(188)
        for _ in range(75):
            effects = blank()
            for i in range(1, 25):
                g, h = rng.randrange(61), rng.randrange(61)
                effects[i] = [g, h, rng.randrange(g+1), rng.randrange(h+1)]
            expected = reference(effects, [0, 1])
            self.assertEqual(lab.select(effects, [0, 1]), expected)
            swapped = [effects[5*j+i] for i, j in PAIRS]
            self.assertEqual(lab.select(swapped, [1, 0]), {k: v[::-1] for k, v in expected.items()})

    def test_reject_bad_priorities(self):
        for order in ([0], [1, 1], [1, 2], [0, -1], [True, False], [0.0, 1], [0, 1, 2], (0, 1)):
            with self.subTest(order=order), self.assertRaises(ValueError):
                lab.select(blank(), order)

    def test_reject_malformed_or_contradictory_evidence(self):
        for data in (blank()[:-1], blank()+[[0]*4], tuple(blank())):
            with self.assertRaises(ValueError):
                lab.select(data, [0, 1])
        for bad in ([0, 0], [0]*5, (0, 0, 0, 0), [2, -1, 0, 0], [1, 2, 2, 0],
                    [3, 0, 1, 1], [1.0, 0, 0, 0], [0, False, 0, 0], [np.int64(1), 0, 0, 0]):
            rows = blank()
            rows[24] = bad
            with self.subTest(row=bad), self.assertRaises(ValueError):
                lab.select(rows, [0, 1])
        rows = blank()
        rows[0] = [1, 0, 0, 0]
        with self.assertRaises(ValueError):
            lab.select(rows, [0, 1])


def normalize(rows):
    return np.array([[round(value*32768/sum(v*v for v in row)**0.5) for value in row]
                     for row in rows.tolist()], dtype=np.int64)


def primal(data):
    n, size, width = data.shape
    x = data.reshape(-1, width).astype(float)
    y = np.repeat(np.eye(n), size, axis=0)
    weights = np.linalg.solve(x.T@x + np.eye(width)*np.square(x).sum()/len(x), x.T@y)
    return normalize(np.rint(weights.T*10**9))


def fixture():
    # The donor carrying a large positive coordinate for one class opposes
    # the private coordinate of the other. The old local fit knows neither.
    initial = np.zeros((2, 4, 4), dtype=np.int64)
    extra = np.zeros((2, 8, 4), dtype=np.int64)
    for i in [0, 1]:
        initial[i, :, i] = [1000, 1001, 1002, 1003]
        extra[i, :, i] = [1, 2, 1, 1, 1, 1, 2, 1]
        extra[i, :, 1-i] = [2, 1, 2, 2, 2, 1, 1, 1]
        extra[i, :, i+2] = [4, 4, 2, 1, 3, 1, 5, 2]
    extra = np.rint(extra/np.linalg.norm(extra, axis=2, keepdims=True)*1024).astype(np.int64)
    banks = [normalize(np.array([[4, 0, 4, 0], [0, 4, 0, -1]])),
             normalize(np.array([[4, 0, -1, 0], [0, 4, 0, 4]]))]
    # A constant KD forecast picks level 4 for price two and 8 for price one.
    y = np.array([[0, 0, 0, 0, 4, 0, 7, 2]], dtype=np.int64)
    model = kd.Assessor.restore(kd.train(np.zeros((1, 11)), y))
    return model, initial, extra, banks


def combine(own, banks, pair):
    if not any(pair):
        return own
    levels = (0, 1, 2, 4, 8)
    return normalize(4*own + levels[pair[0]]*banks[0] + levels[pair[1]]*banks[1])


def forecast(own, banks, extra):
    """The two directional diagonals are unique maxima for both old and revised fits."""
    def correct(head):
        return {(label, pos) for label, rows in enumerate(extra.tolist())
                for pos, x in enumerate(rows)
                if max(range(2), key=lambda k: sum(v*w for v, w in zip(x, head[k].tolist(), strict=True))) == label}
    before = correct(own)
    result = []
    for pair in PAIRS:
        after = correct(combine(own, banks, pair))
        gain, loss = after-before, before-after
        result.append([len(gain), len(loss), sum(i < 4 for _, i in gain), sum(i < 4 for _, i in loss)])
    return result


class Lifecycle(unittest.TestCase):
    def test_all_25_effects_before_revision_and_seven_rebuilt_heads(self):
        model, initial, extra, banks = fixture()
        own = primal(initial)
        updated = primal(np.concatenate([initial, extra], axis=1))
        expected = forecast(own, banks, extra)
        self.assertGreater(len({tuple(row) for row in expected}), 4)
        self.assertNotEqual(expected, forecast(updated, banks, extra))
        run = lab.learn(model, initial, extra, banks)
        self.assertEqual(run.effects, expected)
        order = sorted(range(2), key=lambda i: tuple(sorted(row.astype('<i4').tobytes() for row in banks[i])))
        self.assertEqual(run.order, order)
        decisions = reference(expected, order)
        self.assertEqual(run.selected, decisions)
        self.assertNotEqual(decisions['kg'], [0, 0])
        for method in ARMS:
            np.testing.assert_array_equal(run.head(method), combine(updated, banks, decisions[method]))
        np.testing.assert_array_equal(run.head(), run.head('kg'))

    def test_both_delivery_and_row_permutations(self):
        model, initial, extra, banks = fixture()
        a = lab.learn(model, initial, extra, banks)
        b = lab.learn(model, initial, extra, [x[::-1] for x in banks[::-1]])
        self.assertEqual(a.effects, [b.effects[5*j+i] for i, j in PAIRS])
        self.assertEqual(a.order, b.order[::-1])
        for name in ARMS:
            self.assertEqual(a.selected[name], b.selected[name][::-1])
            np.testing.assert_array_equal(a.head(name), b.head(name))

    def test_canonical_identity_includes_row_multiplicity(self):
        a = np.array([[0, -1], [1, 2], [0, -1]], dtype=np.int64)
        self.assertEqual(lab.key(a), tuple(sorted(row.astype('<i4').tobytes() for row in a)))
        self.assertEqual(lab.key(a), lab.key(a[::-1]))
        self.assertNotEqual(lab.key(a), lab.key(a[[0, 1, 1]]))

    def test_reject_copied_and_local_packets_even_after_row_reordering(self):
        model, initial, extra, banks = fixture()
        for other in (banks[0], banks[0][::-1], primal(initial)[::-1],
                      primal(np.concatenate([initial, extra], axis=1))[::-1]):
            with self.assertRaises(ValueError):
                lab.learn(model, initial, extra, [banks[0], other])

    def test_reject_invalid_width_counts_and_types(self):
        model, initial, extra, banks = fixture()
        for x, y in ((initial[:, :-1], extra), (initial, extra[:, :-1]),
                     (initial, extra[:, :0]), (initial[0], extra), (initial, extra[0]),
                     (initial, extra[:1]), (initial, extra[:, :, :-1]),
                     (initial.astype(float), extra), (initial, extra.astype(bool)),
                     (initial, -extra), (initial*2, extra), (initial*0, extra)):
            with self.assertRaises(ValueError):
                lab.learn(model, x, y, banks)
        for offers in (banks[:1], banks+banks[:1], [banks[0][:1], banks[1]],
                       [banks[0].astype(float), banks[1]], [banks[0]*2, banks[1]]):
            with self.assertRaises(ValueError):
                lab.learn(model, initial, extra, offers)

    def test_no_helpful_offer_returns_retrained_local_head(self):
        model, initial, extra, banks = fixture()
        # Correct labels already win before any incoming rows can help.
        extra[:] = 0
        for i in range(2):
            extra[i, :, i] = np.arange(900, 908)
        run = lab.learn(model, initial, extra, banks)
        self.assertEqual(run.selected, {name: [0, 0] for name in ARMS})
        np.testing.assert_array_equal(run.head(), primal(np.concatenate([initial, extra], axis=1)))

    def test_withdrawal_must_reconsider_the_surviving_choice(self):
        model, initial, extra, banks = fixture()
        run = lab.learn(model, initial, extra, banks)
        self.assertEqual(run.selected['kg'], [2, 4])
        self.assertEqual(run.selected['separate'], [0, 0])
        updated = primal(np.concatenate([initial, extra], axis=1))
        np.testing.assert_array_equal(lab.rebuild(model, initial, extra, banks), run.head())
        for i in [0, 1]:
            stale = run.selected['kg'].copy()
            stale[1-i] = 0
            self.assertFalse(np.array_equal(combine(updated, banks, stale), updated))
            np.testing.assert_array_equal(lab.rebuild(model, initial, extra, [banks[i]]), updated)
        np.testing.assert_array_equal(lab.rebuild(model, initial, extra, []), updated)

    def test_independent_rebuild_does_not_always_fall_back_to_local(self):
        model, initial, extra, banks = fixture()
        extra = np.repeat(extra, 2, axis=1)
        updated = primal(np.concatenate([initial, extra], axis=1))
        # Two rounds of identical lessons turn two repairs into four.
        # The first profitable action for A alone is KD at price two.
        expected = combine(updated, banks, [3, 0])
        self.assertFalse(np.array_equal(expected, updated))
        np.testing.assert_array_equal(lab.rebuild(model, initial, extra, [banks[0]]), expected)
        np.testing.assert_array_equal(lab.rebuild(model, initial, extra, [banks[1]]), updated)
        with self.assertRaises(ValueError):
            lab.rebuild(model, initial, extra, banks+[banks[0]])
        with self.assertRaises(ValueError):
            lab.rebuild(model, initial, extra, [updated[::-1]])

    def test_inputs_and_returned_head_do_not_alias_stored_state(self):
        model, initial, extra, banks = fixture()
        run = lab.learn(model, initial, extra, banks)
        expected = run.head().copy()
        initial.fill(0)
        extra.fill(0)
        for bank in banks:
            bank.fill(0)
        detached = run.head()
        if detached.flags.writeable:
            detached.fill(0)
        np.testing.assert_array_equal(run.head(), expected)
        with self.assertRaises(ValueError):
            run.head('missing')

    def test_reject_menu_overflow_and_negative_indexing(self):
        for invalid in ([-1, 5], [0, 0], [1, 3], [2, 4, 1], [True, 4]):
            run = lab.learn(*fixture())
            run.selected['kg'] = invalid
            with self.subTest(value=invalid), self.assertRaises(ValueError):
                run.head()

    def test_reject_consistent_rewrites_of_a_final_decision(self):
        for action in ('order', 'evidence', 'joint'):
            run = lab.learn(*fixture())
            if action == 'order':
                run.order.reverse()
            elif action == 'evidence':
                run.effects[1][0] += 1
            else:
                run.effects[:] = blank()
            run.selected.update(reference(run.effects, run.order))
            with self.subTest(action=action), self.assertRaises(ValueError):
                run.head()

    def test_control_menus_are_distinct_and_frozen_after_revision(self):
        model, initial, extra, banks = fixture()
        decision = lab.learn(model, initial, extra, banks)
        final = primal(np.concatenate([initial, extra], axis=1))
        controls = ('own', 'quarter', 'half', 'kd2', 'kd')
        for action, name in enumerate(controls):
            np.testing.assert_array_equal(decision.head(name), combine(final, banks, [action, action]))
        self.assertEqual(len({decision.head(k).tobytes() for k in controls}), 5)
        for bank, ids, scales in decision.contributions('kg'):
            for array in (bank, ids, scales):
                with self.assertRaises(ValueError):
                    array.flat[0] = 0

    def test_equal_similarity_slot_permutation_after_refit(self):
        rng = np.random.default_rng(42)
        xy = rng.integers(10, 100, (2, 12, 2))
        xy[0, :, 0] += 22
        xy[1, :, 1] += 22
        examples = np.zeros((2, 12, 4), dtype=np.int64)
        examples[:, :, :2] = np.rint(xy*1024 / np.linalg.norm(xy, axis=2, keepdims=True))
        first = normalize(np.array([[1, 1, 1, 0], [1, 1, 0, 1]]))
        second = normalize(np.array([[1, 1, 2, 0], [1, 1, 0, 2]]))
        model = fixture()[0]
        a = lab.learn(model, examples[:, :8], examples[:, 8:], [first, second])
        b = lab.learn(model, examples[:, :8], examples[:, 8:], [first[::-1], second[::-1]])
        self.assertEqual(a.effects, b.effects)
        self.assertEqual(a.selected, b.selected)
        self.assertFalse(np.array_equal(a.head('half'), a.head('own')))
        for name in (*ARMS, 'quarter', 'half', 'kd2', 'kd'):
            np.testing.assert_array_equal(a.head(name), b.head(name))
