"""KJ with synthetic lessons only. Refit and count every pair in a scalar oracle."""
import unittest

import numpy as np

from vibeweights import refit11kj as lab
if __package__:
    from . import test_pair11kg as synthetic
else:
    import test_pair11kg as synthetic


def fixture(seed=0):
    model, _, _, banks = synthetic.fixture()
    initial = np.zeros((2, 12, 4), dtype=np.int64)
    extra = np.zeros((2, 6, 4), dtype=np.int64)
    rng = np.random.default_rng(seed)
    for i in range(2):
        initial[i, :, i] = np.arange(1001, 1013)
        extra[i, :, i] = rng.integers(5, 9, 6)
        extra[i, :, 1-i] = rng.integers(8, 12, 6)
        extra[i, :, i+2] = rng.integers(8, 12, 6)
    return model, initial, extra, banks


def oracle(initial, extra, banks):
    """The two directional diagonals are clear winners. Verify before using them."""
    tables, cutoffs = [], []
    for omit in ((0, 1), (2, 3), (4, 5), ()):
        keep = [k for k in range(6) if k not in omit]
        train = np.concatenate((initial, extra[:, keep]), axis=1)
        own = synthetic.primal(train)
        left, right = map(synthetic.primal, np.split(train, 2, axis=1))
        products = left @ right.T
        cutoff = max(products[0, 1], products[1, 0])
        if min(products.diagonal()) <= cutoff:
            raise ArithmeticError('fixture no longer has a separating calibration threshold')
        cutoffs.append(int(cutoff))
        for bank in banks:
            edges = own @ bank.T
            if min(edges.diagonal()) <= max(cutoff, edges[0, 1], edges[1, 0]):
                raise ArithmeticError('fixture no longer has unique diagonal matches')
        if not omit:
            break

        def hits(head):
            correct = set()
            for cls in range(2):
                for pos in omit:
                    scores = [sum(a*b for a, b in zip(row, extra[cls, pos].tolist(), strict=True))
                              for row in head.tolist()]
                    if scores.index(max(scores)) == cls:
                        correct.add((cls, pos))
            return correct

        baseline = hits(own)
        table = []
        for pair in synthetic.PAIRS:
            trial = hits(synthetic.combine(own, banks, pair))
            repaired, damaged = trial-baseline, baseline-trial
            table.append([len(repaired), len(damaged), sum(k < 3 for _, k in repaired),
                          sum(k < 3 for _, k in damaged)])
        tables.append(table)
    return tables, cutoffs, own


class Refit(unittest.TestCase):
    def test_exact_positions_and_complete_partition(self):
        for count in (2, 4, 12):
            initial = np.arange(1, 1+count*6).reshape(3, count, 2)
            extra = np.arange(111, 147).reshape(3, 6, 2)
            held = []
            for index in range(3):
                train, block = lab.fold(initial, extra, index)
                start = index*2
                expected = np.concatenate([initial, extra[:, :start], extra[:, start+2:]], axis=1)
                np.testing.assert_array_equal(train, expected)
                np.testing.assert_array_equal(block, extra[:, start:start+2])
                self.assertEqual(np.intersect1d(block, train).size, 0)
                held.append(block)
            np.testing.assert_array_equal(np.concatenate(held, axis=1), extra)

    def test_held_changes_cannot_affect_the_fit_or_cutoff_of_that_fold(self):
        model, initial, extra, banks = fixture()
        original, _ = lab.learn(model, initial, extra, banks)
        for k in range(3):
            changed = extra.copy()
            changed[:, 2*k:2*k+2] += 20
            train, held = lab.fold(initial, extra, k)
            alternate, revised = lab.fold(initial, changed, k)
            np.testing.assert_array_equal(train, alternate)
            self.assertFalse(np.array_equal(held, revised))
            decision, _ = lab.learn(model, initial, changed, banks)
            self.assertEqual(decision.cutoffs[k], original.cutoffs[k])
            self.assertNotEqual(decision.cutoffs[-1], original.cutoffs[-1])
            self.assertFalse(np.array_equal(decision.own, original.own))

    def test_all_75_comparisons_and_final_classifiers(self):
        for seed in (0, 1, 2):
            model, initial, extra, banks = fixture(seed)
            tables, cutoffs, final = oracle(initial, extra, banks)
            decision, actual = lab.learn(model, initial, extra, banks)
            self.assertEqual(tables, actual)
            self.assertTrue(all(type(v) is int for table in actual for row in table for v in row))
            self.assertEqual(decision.cutoffs, cutoffs)
            effects = np.sum(tables, axis=0).tolist()
            self.assertEqual(decision.effects, effects)
            order = sorted(range(2), key=lambda k: tuple(sorted(row.astype('<i4').tobytes()
                                                               for row in banks[k])))
            expected = synthetic.reference(effects, order)
            self.assertEqual(decision.selected, expected)
            np.testing.assert_array_equal(decision.own, final)
            for name in synthetic.ARMS:
                np.testing.assert_array_equal(decision.head(name), synthetic.combine(final, banks, expected[name]))

    def test_early_slice_uses_original_time_not_local_pair_position(self):
        _, (first, middle, last) = lab.learn(*fixture(1))
        self.assertTrue(all(row[:2] == row[2:] for row in first))
        self.assertTrue(any(row[0] > 0 for row in first))
        self.assertTrue(any(row[2] > 0 for row in middle))
        self.assertTrue(any(row[0] > row[2] for row in middle))
        self.assertTrue(any(row[3] > 0 for row in middle))
        self.assertTrue(any(row[0] or row[1] for row in last))
        self.assertTrue(all(row[2:] == [0, 0] for row in last))

    def test_source_exchange_transposes_every_fold(self):
        model, initial, extra, banks = fixture()
        before, tables = lab.learn(model, initial, extra, banks)
        after, swapped = lab.learn(model, initial, extra, [x[::-1] for x in banks[::-1]])
        for a, b in zip(tables, swapped, strict=True):
            self.assertEqual(a, [b[5*j+i] for i, j in synthetic.PAIRS])
        for method in synthetic.ARMS:
            self.assertEqual(before.selected[method], after.selected[method][::-1])
            np.testing.assert_array_equal(before.head(method), after.head(method))

    def test_joint_only_benefit_must_not_survive_withdrawal(self):
        model, initial, extra, banks = fixture(0)
        decision, _ = lab.learn(model, initial, extra, banks)
        self.assertEqual(decision.selected['kg'], [2, 3])
        self.assertEqual(decision.selected['separate'], [0, 0])
        local = synthetic.primal(np.concatenate((initial, extra), axis=1))
        self.assertFalse(np.array_equal(decision.head(), local))
        for remaining in (banks[:1], banks[1:], []):
            np.testing.assert_array_equal(lab.rebuild(model, initial, extra, remaining), local)

    def test_rebuild_can_activate_a_previously_unused_survivor(self):
        model, initial, extra, banks = fixture(2)
        decision, _ = lab.learn(model, initial, extra, banks)
        self.assertEqual(decision.selected['kg'], [3, 0])
        self.assertEqual(decision.selected['separate'], [3, 4])
        local = synthetic.primal(np.concatenate((initial, extra), axis=1))
        np.testing.assert_array_equal(lab.rebuild(model, initial, extra, banks), decision.head())
        for pos, pair in enumerate(([3, 0], [0, 4])):
            head = lab.rebuild(model, initial, extra, [banks[pos]])
            self.assertFalse(np.array_equal(head, local))
            np.testing.assert_array_equal(head, synthetic.combine(local, banks, pair))

    def test_invalid_folds_and_revisions(self):
        model, initial, extra, banks = fixture()
        for index in (-1, 3, True, 0.0, np.int64(1)):
            with self.assertRaises(ValueError):
                lab.fold(initial, extra, index)
        for x, y in ((initial[:, :0], extra), (initial[:, :-1], extra), (initial, extra[:, :4]),
                     (initial, extra[:, :5]), (initial, np.repeat(extra, 2, axis=1)),
                     (initial, extra[:, :, :-1]), (initial, extra[:1]), (initial, extra[0]),
                     (initial, extra.astype(float)), (initial.astype(bool), extra),
                     (initial, extra*0), (initial, -extra), (initial*2, extra)):
            with self.assertRaises(ValueError):
                lab.fold(x, y, 0)
            with self.assertRaises(ValueError):
                lab.learn(model, x, y, banks)
            with self.assertRaises(ValueError):
                lab.rebuild(model, x, y, [])

    def test_copies_in_folds_or_final_fit_are_rejected(self):
        model, initial, extra, banks = fixture()
        duplicates = [banks[0], banks[0][::-1], synthetic.primal(np.concatenate([initial, extra], axis=1))]
        for k in range(3):
            kept = [p for p in range(6) if p//2 != k]
            duplicates.append(synthetic.primal(np.concatenate([initial, extra[:, kept]], axis=1)))
        for duplicate in duplicates:
            with self.assertRaises(ValueError):
                lab.learn(model, initial, extra, [banks[0], duplicate])
        for malformed in (banks[:1], [], banks+banks[:1], [banks[0], banks[1][:1]]):
            with self.assertRaises(ValueError):
                lab.learn(model, initial, extra, malformed)

    def test_fold_provenance_and_detached_inputs(self):
        model, initial, extra, banks = fixture()
        decision, trials = lab.learn(model, initial, extra, banks)
        expected = decision.head().copy()
        initial.fill(0)
        extra.fill(0)
        banks[0].fill(0)
        trials[0][2][0] += 1
        np.testing.assert_array_equal(decision.head(), expected)
        decision.effects[2][0] += 1
        with self.assertRaises(ValueError):
            decision.head()
