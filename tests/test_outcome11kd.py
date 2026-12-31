"""KD estimator contracts and teaching boundaries on synthetic data only."""
from copy import deepcopy
from itertools import combinations_with_replacement, islice
from random import Random
import unittest
from unittest.mock import patch

import numpy as np

from scripts import teach11kd as teaching
from vibeweights import outcome11kd as kd


def model():
    """An independently constructed wire record, not a result of kd.train."""
    return dict(schema='vw-estimator-1', published=0, rows=4, outcomes=[0]*8,
                center=[0]*11, scale=[10**8]*11,
                linear=[[0]*8 for _ in range(12)], quadratic=[[0]*8 for _ in range(78)])


class Design(unittest.TestCase):
    def test_feature_order_and_all_cross_products(self):
        raw = np.array([range(-8, 3), range(11, 0, -1)], dtype=float)
        expected = [[1]+row+[a*b for a, b in combinations_with_replacement(row, 2)]
                    for row in raw.tolist()]
        np.testing.assert_array_equal(kd.design(raw, True), expected)
        np.testing.assert_array_equal(kd.design(raw, False), np.array(expected)[:, :12])

    def test_directed_margins_and_absent_slot(self):
        samples = np.repeat((np.eye(3, dtype=int)*1024)[:, None], 2, axis=1)
        local = kd.jy.Local(samples, np.eye(3, dtype=int)*32768, 32768**2//4)
        donor = np.array([[2, 6, -4], [7, 1, 2], [0, 0, 0]])*4096
        expected = [[7/8, 5/8, 5/8, 5/8, 1, 1, 2/3, 2/3, 1/10, 0, 7/8],
                    [6/8, 4/8, 4/8, 5/8, 1, 1, 2/3, 2/3, 1/10, 0, 6/8]]
        for order, targets in [([0, 1, 2], [1, 0, -1]), ([1, 2, 0], [0, 2, -1])]:
            ids, confirmed, table = kd.describe(local, donor[order])
            np.testing.assert_array_equal(ids, targets)
            np.testing.assert_array_equal(confirmed, [True, True, False])
            np.testing.assert_array_equal(table, expected)
        missing = np.zeros_like(donor)
        ids, _, table = kd.describe(local, missing)
        self.assertEqual(table.shape, (0, 11))
        np.testing.assert_array_equal(kd.Assessor.restore(model()).choose(ids, table), [0, 0, 0])

    def test_zeros_are_real_competitors_in_an_incomplete_offer(self):
        examples = np.repeat((np.eye(3, dtype=int)*1024)[:, None], 2, axis=1)
        local = kd.jy.Local(examples, np.eye(3, dtype=int)*32768, 0)
        donor = np.array([[4, -1, -2], [0, 0, 0], [-1, 2, -2]])*4096
        _, _, table = kd.describe(local, donor)
        self.assertEqual(table[0, 2], 5/8)  # competing local targets are both negative
        self.assertEqual(table[0, 3], 4/8)  # empty donor column beats the negative one

    def test_constant_decimal_column_uses_one_and_roundtrips(self):
        record = kd.train(np.full((3, 11), 0.1), np.ones((3, 8), int))
        self.assertEqual(record['scale'], [10**8]*11)
        result = kd.Assessor.restore(record)
        for method in ('constant', 'linear', 'quadratic'):
            np.testing.assert_array_equal(result.potential(np.full((2, 11), 0.1), method),
                                          np.full((2, 4, 2), 10**6))

    def test_training_rejects_nonconstant_but_unexportable_scale(self):
        x = np.zeros((4, 11))
        x[:, 0] = np.arange(4)*1e-10
        with self.assertRaises((ValueError, ArithmeticError)):
            kd.train(x, np.ones((4, 8), int))

    def test_orthogonal_closed_form_penalty_and_unpenalized_mean(self):
        # Four equally frequent sign pairs. Only their product contributes to output 2.
        a = np.array([-1, -1, 1, 1])
        b = np.array([-1, 1, -1, 1])
        x = np.zeros((4, 11))
        x[:, 0], x[:, 1] = 4+2*a, 8+3*b
        y = np.full((4, 8), 10)
        y[:, 0] += a
        y[:, 1] += 2*b
        y[:, 2] += 3*a*b
        record = kd.train(x, y)
        self.assertEqual(record, kd.train(x[::-1], y[::-1]))
        self.assertEqual(record['center'], [4*10**8, 8*10**8]+[0]*9)
        self.assertEqual(record['scale'], [2*10**8, 3*10**8]+[10**8]*9)
        for name, height in [('linear', 12), ('quadratic', 78)]:
            weights = np.zeros((height, 8), dtype=int)
            weights[0] = 10*10**8
            weights[1, 0] = round(10**8*100/101)
            weights[2, 1] = round(10**8*200/101)
            if name == 'quadratic':
                weights[13, 2] = round(10**8*300/101)
            np.testing.assert_array_equal(record[name], weights)
        assessor = kd.Assessor.restore(record)
        for method in ('constant', 'linear', 'quadratic'):
            expected = np.full((4, 8), 10*10**6)
            if method != 'constant':
                expected[:, 0] += a*round(10**6*100/101)
                expected[:, 1] += b*round(10**6*200/101)
            if method == 'quadratic':
                expected[:, 2] += a*b*round(10**6*300/101)
            np.testing.assert_array_equal(assessor.potential(x, method), expected.reshape(4, 4, 2))

    def test_repairs_and_damage_cannot_count_the_same_answer_twice(self):
        x = np.zeros((2, 11))
        counts = np.tile([80, 80], (2, 4))
        record = kd.train(x, counts)
        kd.Assessor.restore(record)
        counts[0, 7] = 81
        counts[1, 7] = 79  # total remains valid. The first example is impossible.
        with self.assertRaises(ValueError):
            kd.train(x, counts)
        record['outcomes'][1] += 1
        with self.assertRaises(ValueError):
            kd.Assessor.restore(record)

    def test_reject_invalid_training_data(self):
        x, y = np.zeros((4, 11)), np.zeros((4, 8), int)
        for bad in (x.tolist(), x[:0], x[:, :-1], x.ravel(), x.astype('f4'), x.astype(int),
                    np.full_like(x, np.nan), np.full_like(x, np.inf)):
            with self.assertRaises(ValueError):
                kd.train(bad, y)
        for bad in (y.tolist(), y[:3], y[:, :-1], y.astype(float), y.astype(bool), y-1, y+161):
            with self.assertRaises(ValueError):
                kd.train(x, bad)


class Decision(unittest.TestCase):
    def test_positive_tie_price_avoidance_and_arbitrary_precision(self):
        data = model()
        data['outcomes'] = [12, 4, 16, 8, 4, 0, 4, 0]
        data['linear'][0] = [3*10**8, 10**8, 4*10**8, 2*10**8, 10**8, 0, 10**8, 0]
        data['quadratic'][0] = data['linear'][0].copy()
        judge = kd.Assessor.restore(data)
        ids, x = np.array([-1, 2, -1, 0]), np.zeros((2, 11))
        for method in ('constant', 'linear', 'quadratic'):
            for price, expected in [(1, 1), (2, 1), (3, 4), (10**100, 4)]:
                np.testing.assert_array_equal(judge.choose(ids, x, price, method),
                                              [0, expected, 0, expected])
        data['outcomes'] = [8, 4]*4
        np.testing.assert_array_equal(kd.Assessor.restore(data).choose(ids, x, 2, 'constant'), 0)

    def test_clip_before_net_and_round_to_even(self):
        data = model()
        data['quadratic'][0] = [-10**8, -2*10**8, 50, 0, 150, 0, 250, 0]
        judge = kd.Assessor.restore(data)
        x = np.zeros((1, 11))
        self.assertEqual(judge.potential(x).tolist(), [[[0, 0], [0, 0], [2, 0], [2, 0]]])
        self.assertEqual(judge.choose(np.array([-1, 0]), x).tolist(), [0, 4])

    def test_permutation_and_export_detachment(self):
        entry = model()
        entry['linear'][1] = [10**8, 0, -10**8, 0, 0, 0, 0, 0]
        judge = kd.Assessor.restore(entry)
        entry['linear'][1][0] = 0
        ids = np.array([2, -1, 0])
        x = np.zeros((2, 11))
        x[:, 0] = [1, -1]
        self.assertEqual(judge.choose(ids, x, method='linear').tolist(), [1, 0, 2])
        self.assertEqual(judge.choose(ids[::-1], x[::-1], method='linear').tolist(), [2, 0, 1])

    def test_reject_invalid_slots_prices_observations_and_methods(self):
        judge = kd.Assessor.restore(model())
        ids, x = np.array([1, 0]), np.zeros((2, 11))
        for bad in (0, -1, True, 1.0, np.int64(1), '1'):
            with self.assertRaises(ValueError):
                judge.choose(ids, x, bad)
        for bad in (np.array([0, 0]), ids+1, ids-2, ids.astype(bool), ids.astype(float),
                    np.array([0, -1]), ids[:, None]):
            with self.assertRaises(ValueError):
                judge.choose(bad, x)
        for bad in (x.tolist(), x.astype('f4'), x.astype(int), x[:, :-1], x[None],
                    np.full_like(x, np.nan), np.full_like(x, np.inf)):
            with self.assertRaises(ValueError):
                judge.potential(bad, 'constant')
        with self.assertRaises(ValueError):
            judge.choose(ids, x, method='oracle')

    def test_export_requires_strict_shape_type_and_range(self):
        original = model()
        for key in original:
            record = original.copy()
            del record[key]
            with self.assertRaises(ValueError):
                kd.Assessor.restore(record)
        for key, value in [('schema', 'old'), ('published', False), ('published', 1), ('rows', 0),
                           ('rows', True), ('rows', 2**45), ('extra', 0), ('outcomes', [641]*8),
                           ('outcomes', [-1]*8), ('center', [0]*10), ('scale', [0]*11),
                           ('scale', [1.0]*11), ('linear', [[0]*8]*11), ('quadratic', [[0]*7]*78)]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                kd.Assessor.restore(dict(original, **{key: value}))
        for key in ('linear', 'quadratic'):
            for value in (True, 1.0, '0', None, 2**53, -(2**53), np.int64(0)):
                record = deepcopy(original)
                record[key][-1][-1] = value
                with self.assertRaises(ValueError):
                    kd.Assessor.restore(record)

    def test_overflow_is_rejected_before_integer_conversion(self):
        for v in (np.inf, np.nan, 2**53/10**8, -(2**53)/10**8):
            with self.assertRaises(ArithmeticError):
                kd.quantize(np.array([v]))
        entry = model()
        entry['linear'][1][0] = 10**8
        judge = kd.Assessor.restore(entry)
        with self.assertRaises(ArithmeticError):
            judge.potential(np.full((1, 11), 2**52/10**6), 'linear')


def classrooms():
    # One basis coordinate per synthetic class, last coordinate identifies the example.
    # A too-short block with an invalid class marker must never be sampled.
    pool = [np.full((35, 41), -1, dtype=int)]
    for i in range(40):
        block = np.zeros((36, 41), int)
        block[:, i] = 1000
        block[:, -1] = np.arange(1, 37)
        pool.append(block)
    return pool


class Teaching(unittest.TestCase):
    def test_seed_sampling_separates_donor_local_and_outcome_rows(self):
        pool = classrooms()
        draw = Random('kd-lesson-bank-81000')
        classes = draw.sample(list(range(1, 41)), 40)
        selected = np.array([pool[k][draw.sample(list(range(36)), 36)] for k in classes])
        order = Random('kd-offer-bank-81000').sample(list(range(20)), 20)
        describe, effects = kd.describe, kd.jy.effects
        observed = []

        def inspect(local, bank):
            index = len(observed)
            width = (12, 18)[index//5]
            keep = (20, 10, 2, 1, 0)[index % 5]
            np.testing.assert_array_equal(local.lessons, selected[:20, 10:10+width])
            expected = [classes[j+(0 if i < keep else 20)]-1 for i, j in enumerate(order)]
            np.testing.assert_array_equal(bank[:, :-1].argmax(1), expected)
            observed.append((width, keep))
            return describe(local, bank)

        def evaluate(own, bank, ids, exam, labels):
            np.testing.assert_array_equal(exam, selected[:20, 28:36].reshape(160, 41))
            np.testing.assert_array_equal(labels, np.repeat(np.arange(20), 8))
            return effects(own, bank, ids, exam, labels)

        # Only the previous pool interface is substituted. Private sentinel objects
        # stand in for the two forbidden prior evaluation arrays.
        with patch.object(teaching.previous, 'panels', return_value={'bank': (pool, object(), object())}), \
                patch.object(kd, 'describe', inspect), patch.object(kd.jy, 'effects', evaluate):
            blocks = list(islice(teaching.lessons('synthetic'), 10))
        self.assertEqual(len(observed), 10)
        for (x, y), (n, _) in zip(blocks, observed, strict=True):
            self.assertEqual(x.shape, (len(y), 11))
            self.assertEqual(y.shape, (len(x), 8))
            self.assertTrue((x[:, 8] == n/20).all())
            self.assertFalse(y.any())  # all local and shared directions predict correctly

    def test_training_rejects_too_few_eligible_classes(self):
        inputs = {'bank': (classrooms()[:-1], object(), object())}
        with patch.object(teaching.previous, 'panels', return_value=inputs), self.assertRaises(ValueError):
            next(teaching.lessons('synthetic'))

    def test_stacking_preserves_feature_outcome_pairs(self):
        # Keep the estimator and its serialization real. Substitute the batches so
        # that a dropped batch, a row permutation in y only or a wrong reshape shows up.
        xs = np.zeros((8, 11))
        xs[:, 0] = [1, -1]*4
        ys = np.tile(np.arange(8), (8, 1))
        ys[:, 0] = np.where(xs[:, 0] == 1, 4, 0)
        batches = [(xs[:3], ys[:3]), (xs[3:3], ys[3:3]), (xs[3:], ys[3:])]
        with patch.object(teaching, 'lessons', return_value=iter(batches)):
            exported = teaching.fit('synthetic')
        self.assertEqual(exported['rows'], 8)
        self.assertEqual(exported['outcomes'], [16, 8, 16, 24, 32, 40, 48, 56])
        self.assertEqual(exported['linear'][1][0], round(2*10**8*100/101))
        self.assertEqual(kd.Assessor.restore(exported).average[0], 2.0)
