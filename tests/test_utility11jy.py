"""Small full-rebuild references for the cross-fitted contribution selector."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from scripts import home11jz as data
from scripts import utility11jy as runner
from vibeweights import utility11jy as lab


def slow(own, bank, ids, exam, gold):
    def correct(head):
        return [max(range(len(head)), key=lambda i: sum(a*b for a, b in zip(row, head[i], strict=True))) == answer
                for row, answer in zip(exam.tolist(), gold.tolist(), strict=True)]
    original = own.tolist()
    old = correct(original)
    expected = np.zeros((len(ids), 5, 2), dtype=np.int64)
    for i, index in enumerate(ids.tolist()):
        if index < 0:
            continue
        for k, scale in enumerate((1, 2, 4, 8), 1):
            total = [4*a + scale*b for a, b in zip(original[i], bank[index].tolist(), strict=True)]
            length = sum(v*v for v in total)**0.5
            alternative = original.copy()
            if length:
                alternative[i] = [round(x*32768/length) for x in total]
            after = correct(alternative)
            for before, now in zip(old, after, strict=True):
                if before != now:
                    expected[i, k, int(before)] += 1
    return expected


def fixture():
    rng = np.random.default_rng(42)
    x = rng.integers(1, 50, (4, 12, 12), dtype=np.int64)
    for i in range(len(x)):
        x[i, :, i] += 800
    return x


class ChangedDecisions(unittest.TestCase):
    def test_integer_rebuilds(self):
        rng = np.random.default_rng(467)
        changed = np.zeros(2, dtype=int)
        for t in range(80):
            n, d = (int(k) for k in rng.integers(2, 9, 2))
            own = rng.integers(-30000, 30001, (n, d), dtype=np.int16)
            bank = rng.integers(-32768, 32769, (n, d), dtype=np.int32)
            x = rng.integers(0, 1025, (11, d), dtype=np.int16)
            gold = rng.integers(0, n, len(x))
            ids = rng.permutation(n)
            if t % 2:
                ids[-1] = -1
                own[0] = own[1]
                x[0] = 0
            expected = slow(own, bank, ids, x, gold)
            result = lab.effects(own, bank, ids, x, gold)
            np.testing.assert_array_equal(result, expected)
            changed += result.sum(axis=(0, 1))
        self.assertTrue(all(changed > 100))

    def test_tied_winner_and_missing_rows(self):
        a = np.array([[32768, 0], [32768, 0], [0, 32768]])
        bank = np.array([[0, 32768], [0, 0], [0, 0]])
        p = np.array([0, -1, -1])
        x = np.array([[1, 0], [1, 1], [1, 0], [0, 0]])
        y = np.array([0, 1, 1, 1])
        counts = lab.effects(a, bank, p, x, y)
        np.testing.assert_array_equal(counts, slow(a, bank, p, x, y))
        self.assertEqual(list(counts[0, 3]), [1, 1])

    def test_no_proposals(self):
        a = np.eye(3, dtype=int)
        self.assertFalse(lab.effects(a, a, np.full(3, -1), a, np.arange(3)).any())

    def test_bad_assignments_inputs_and_empty_bank(self):
        a = np.eye(3, dtype=int)
        ids = np.arange(3)
        for override in ([1, 1, 2], [-2, 0, 1], [1, 2, 3], [0, 1], [True]*3):
            with self.assertRaises(ValueError):
                lab.effects(a, a, np.array(override), a, ids)
        for bank in (a*0, a*32769, a[:2], a.astype(float)):
            with self.assertRaises(ValueError):
                lab.effects(a, bank, ids, a, ids)
        for exam, gold in ((a[:2], ids), (a*1025, ids), (-a, ids), (a, ids+1), (a, ids.astype(float))):
            with self.assertRaises(ValueError):
                lab.effects(a, a, ids, exam, gold)


class Estimate(unittest.TestCase):
    def test_no_peeking_at_held_lessons(self):
        x = fixture()
        b = lab.prepare(x)
        x[:, 1::3] = 1
        c = lab.prepare(x)
        for index in (0, 2):
            self.assertFalse(np.array_equal(b[1][index][0].own, c[1][index][0].own))
        l, r = b[1][1], c[1][1]
        np.testing.assert_array_equal(l[0].own, r[0].own)
        self.assertEqual(l[0].cutoff, r[0].cutoff)
        self.assertFalse(np.array_equal(l[1], r[1]))
        self.assertFalse(np.array_equal(b[0].lessons, x))
        for fold, (local, held, labels) in enumerate(b[1]):
            self.assertEqual(len(held), 16)
            self.assertEqual(len(set(map(bytes, held)) & set(map(bytes, local.lessons.reshape(-1, 12)))), 0)
            np.testing.assert_array_equal(labels, np.repeat(np.arange(4), 4))

    def test_all_eligible_and_permuted(self):
        x = fixture()
        prep = lab.prepare(x)
        bank = lab.ju.unit(lab.ju.ridge(x[:, :5]))
        a = lab.estimate(prep, bank)
        b = lab.estimate(prep, bank[::-1])
        self.assertGreater(a.observed, 0)
        np.testing.assert_array_equal(a.ids, np.arange(4))
        np.testing.assert_array_equal(b.ids, np.arange(3, -1, -1))
        np.testing.assert_array_equal(a.direct, b.direct)
        np.testing.assert_array_equal(a.pooled, b.pooled)
        self.assertFalse(a.choose().any())

    def test_group_price_and_ties(self):
        bank = np.eye(2, dtype=int)
        both = np.array([True, False])
        personal = np.zeros((2, 5, 2), dtype=np.int64)
        personal[0, 1] = [3, 1]
        personal[0, 2] = [4, 2]
        pooled = np.zeros_like(personal)
        pooled[1, 3] = [6, 1]
        e = lab.Evidence(bank, np.arange(2), both, both, personal, pooled, np.array([0, 6]), 6)
        self.assertEqual(e.choose().tolist(), [4, 0])
        self.assertEqual(e.choose(mode='single').tolist(), [1, 0])
        self.assertEqual(e.choose(4).tolist(), [4, 0])
        self.assertEqual(e.choose(6).tolist(), [0, 0])
        self.assertEqual(e.choose(10**25).tolist(), [0, 0])
        for bad in (False, 1.0, -1, 0):
            with self.assertRaises(ValueError):
                e.choose(bad)
        with self.assertRaises(ValueError):
            e.choose(mode='oracle')

    def test_wrong_fold_sizes_and_empty_data(self):
        x = fixture()
        for bad in [x[:, :5], x[:, :0], x[:1], x*0, x - 100, x*3, x.astype(float), x[0]]:
            with self.assertRaises(ValueError):
                lab.prepare(bad)

    def test_compose_exactly_and_withdraw(self):
        local = np.array([[32768, 0], [0, 32768]])
        a = (np.array([[-32768, 0], [1, 0]]), np.array([0, -1]), np.array([4, 0]))
        b = (np.array([[0, 32768], [2, 1]]), np.array([0, -1]), np.array([2, 0]))
        np.testing.assert_array_equal(lab.compile_head(local, []), local)
        np.testing.assert_array_equal(lab.compile_head(local, [a]), local)
        for items in ([a, b], [b, a]):
            np.testing.assert_array_equal(lab.compile_head(local, items), [[0, 32768], [0, 32768]])
        for bad in ([a, a], [a, (a[0][::-1], *a[1:])], [(local[::-1], *a[1:])]):
            with self.assertRaises(ValueError):
                lab.compile_head(local, bad)
        for scales in [[4, 2], [3, 0], [-1, 0], [8, 0, 0], [0., 0.]]:
            with self.assertRaises(ValueError):
                lab.compile_head(local, [(*a[:2], np.array(scales))])


class Material(unittest.TestCase):
    def test_wrong_file_stops_before_training(self):
        with TemporaryDirectory() as d:
            Path(d, 'home.csv').write_text('answer\n')
            with self.assertRaisesRegex(ValueError, 'different home corpus'):
                data.schools(d)

    def test_author_and_panel_boundaries(self):
        for who in ('null', '', ' 1', '0', '-1', '３', '005', 1, None):
            with self.assertRaises(ValueError):
                data.bucket(who)
        for who in ('106', '22', '5'):
            expected = int(sha256(('jz/'+who).encode()).hexdigest()[:16], 16) % 10
            self.assertEqual(data.bucket(who), expected)
        blocks = [(np.zeros((33, 2)), *[np.full((12, 2), i) for i in range(6, 10)])]
        for panel in (7, 8, 9):
            self.assertTrue(np.all(data.questions(blocks, panel) == panel))
        for bad in (6, 10, -1, 8.0, True):
            with self.assertRaises(ValueError):
                data.questions(blocks, bad)

    def test_same_teacher_no_identity_hint(self):
        eye = np.eye(20, dtype=int)
        a, t = runner.offer(27852, 0, 1, 'one', eye, -eye, eye)
        b, u = runner.offer(27852, 0, 1, 'solo', eye, -eye, eye)
        np.testing.assert_array_equal(t, u)
        np.testing.assert_array_equal(a[0], b[0])
        self.assertFalse(b[1:].any())
        self.assertEqual((u >= 0).sum(), 1)


class AnonymousRows(unittest.TestCase):
    def test_partial_agrees_with_sorted_ju(self):
        rng = np.random.default_rng(907)
        for n in (2, 4, 9):
            local = rng.integers(-4, 5, (n, 8))
            bank = rng.integers(-4, 5, (n, 8))
            bank[-1] = 0
            order = np.asarray(sorted(range(n), key=lambda j: bank[j].astype('<i4').tobytes()))
            for t in (0, -20, 1, 20, 2**48):
                ids = lab.ju.links(local, bank[order], t)['learned']
                np.testing.assert_array_equal(lab.assigned(local, bank, t),
                                              np.where(ids >= 0, order[ids], -1))
        for t in (True, .1, 2**48+1):
            with self.assertRaises(ValueError):
                lab.assigned(local, bank, t)

    def test_equal_similarity_distinct_contents(self):
        random = np.random.default_rng(42)
        xy = random.integers(10, 100, (2, 12, 2))
        xy[0, :, 0] += 22
        xy[1, :, 1] += 22
        x = np.zeros((2, 12, 4), dtype=int)
        x[:, :, :2] = np.rint(xy*1024 / np.linalg.norm(xy, axis=2, keepdims=True))
        prep = lab.prepare(x)
        bank = lab.ju.unit(np.array([[1, 1, 1, 0], [1, 1, 0, 1]]))
        heads = []
        for rows in (bank, bank[::-1]):
            decision = lab.estimate(prep, rows)
            self.assertTrue(decision.choose().any())
            heads.append(lab.compile_head(prep[0].own, [(rows, decision.ids, decision.choose())]))
        np.testing.assert_array_equal(*heads)
