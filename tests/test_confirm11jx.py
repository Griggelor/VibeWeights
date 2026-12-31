"""Independent integer oracle and counterexamples for PT11JX."""
from random import Random
import unittest

import numpy as np

from vibeweights.confirm11jx import confirm


def oracle(samples, received, proposed):
    """Enumerate classes and slots, retaining every tie instead of taking argmax."""
    groups, rows, links = samples.tolist(), received.tolist(), proposed.tolist()
    half = len(groups[0])//2
    result = {key: [-1]*len(groups) for key in ('joint', 'split', 'mutual')}

    def score(i, j, begin, end):
        return sum(a*b for example in groups[i][begin:end]
                   for a, b in zip(example, rows[j], strict=True))

    def wins(i, j, start, end, reverse=False):
        target = score(i, j, start, end)
        if target <= 0:
            return False
        for other in range(len(groups)):
            if other != i and score(other, j, start, end) >= target:
                return False
            if reverse and other != j and score(i, other, start, end) >= target:
                return False
        return True

    for i, j in enumerate(links):
        if j < 0:
            continue
        if wins(i, j, 0, 2*half):
            result['joint'][i] = j
        for rule in ('split', 'mutual'):
            if all(wins(i, j, start, start+half, rule == 'mutual') for start in (0, half)):
                result[rule][i] = j
    return result


class Confirmation(unittest.TestCase):
    def check(self, x, w, p, expected):
        before = [v.copy() for v in (x, w, p)]
        actual = confirm(x, w, p)
        self.assertEqual(set(actual), {'joint', 'split', 'mutual'})
        for name, result in actual.items():
            self.assertIsInstance(result, np.ndarray)
            self.assertEqual(result.dtype, np.dtype(np.int64))
            self.assertEqual(result.shape, p.shape)
            self.assertEqual(result.tolist(), expected[name], name)
        for old, current in zip(before, (x, w, p), strict=True):
            np.testing.assert_array_equal(old, current)

    def test_partial_permutation_is_never_completed(self):
        x = np.repeat(np.eye(4, dtype=int)[:, None], 2, axis=1)
        w = np.eye(4, dtype=int)[[2, 0, 3, 1]]
        p = np.array([1, -1, 0, -1], dtype=np.int16)
        self.check(x, w, p, dict.fromkeys(('joint', 'split', 'mutual'), [1, -1, 0, -1]))

    def test_one_live_direction_and_empty_offer(self):
        x = np.repeat(np.eye(3, dtype=int)[:, None], 2, axis=1)
        w = np.zeros((3, 3), int)
        names = ('joint', 'split', 'mutual')
        self.check(x, w, np.full(3, -1), dict.fromkeys(names, [-1]*3))
        w[2, 1] = 1
        self.check(x, w, np.array([-1, 2, -1]), dict.fromkeys(names, [-1, 2, -1]))

    def test_half_tie_and_half_reversal(self):
        for other in (2, 3):
            x = np.array([[[5], [2]], [[0], [other]]])
            w = np.array([[1], [0]])
            self.check(x, w, np.array([0, -1]),
                       dict(joint=[0, -1], split=[-1, -1], mutual=[-1, -1]))

    def test_equal_best_and_unique_nonpositive_rejected(self):
        w = np.array([[1, -1], [0, 0]])
        for row in ([1, 1], [0, 1], [2, 1]):
            rival = [2, 1] if row == [2, 1] else [0, 2]
            x = np.array([[row, row], [rival, rival]])
            self.check(x, w, np.array([0, -1]),
                       dict.fromkeys(('joint', 'split', 'mutual'), [-1, -1]))

    def test_unproposed_competitor_disqualifies_only_mutual(self):
        x = np.array([[[3, 1], [1, 2]], [[0, 1], [0, 1]]])
        for rival in ([0, 1], [0, 2]):
            w = np.array([[2, 0], rival])
            self.check(x, w, np.array([0, -1]),
                       dict(joint=[0, -1], split=[0, -1], mutual=[-1, -1]))

    def test_large_scores_and_negative_extreme(self):
        x = np.full((2, 4, 129), 1024, dtype=np.int16)
        x[1, :, 0] = 1023
        w = np.full((2, 129), 32768, dtype=np.int32)
        w[1] = -32768
        self.check(x, w, np.array([0, 1], dtype=np.int8),
                   dict.fromkeys(('joint', 'split', 'mutual'), [0, -1]))

    def test_lesson_sum_exceeds_signed_32_bits(self):
        # Broadcast repeated, legal observations without storing millions of rows.
        x = np.broadcast_to(np.array([1024, 0], np.int16)[:, None, None], (2, 2**22, 1))
        w = np.array([[1], [0]], np.int16)
        actual = confirm(x, w, np.array([0, -1]))
        for key in ('joint', 'split', 'mutual'):
            self.assertEqual(actual[key].tolist(), [0, -1])

    def test_randomized_reference(self):
        rng = Random(82917)
        for _ in range(120):
            n, m, d = rng.randint(2, 7), 2*rng.randint(1, 5), rng.randint(1, 8)
            x = np.array([rng.randrange(6) for _ in range(n*m*d)], dtype=np.int16).reshape(n, m, d)
            w = np.array([rng.randint(-3, 3) for _ in range(n*d)], dtype=np.int32).reshape(n, d)
            p = np.array(rng.sample(range(n), n), dtype=np.int8)
            for i, j in enumerate(p):
                if not w[j].any() or rng.random() < .25:
                    p[i] = -1
            self.check(x, w, p, oracle(x, w, p))

    def test_invalid_shapes(self):
        x, w, p = np.ones((3, 4, 2), int), np.ones((3, 2), int), np.arange(3)
        for args in [(x[:1], w[:1], p[:1]), (x[:, :3], w, p), (x[:, :0], w, p),
                     (x[:, :, :0], w[:, :0], p), (x[0], w, p), (x, w.T, p),
                     (x, w[:2], p), (x, w, p[:2]), (x, w, p[:, None])]:
            with self.assertRaises(ValueError):
                confirm(*args)

    def test_invalid_types_and_values(self):
        x, w, p = np.ones((3, 2, 1), int), np.ones((3, 1), int), np.arange(3)
        for dtype in (float, bool, np.uint32):
            for i in range(3):
                args = [x, w, p]
                args[i] = args[i].astype(dtype)
                with self.assertRaises(ValueError):
                    confirm(*args)
        for wrong in ([-2, 1, 2], [3, 1, 2], [1, 1, -1]):
            with self.assertRaises(ValueError):
                confirm(x, w, np.array(wrong))
        for args in [(-x, w, p), (1025*x, w, p), (x, 32769*w, p), (x, -32769*w, p),
                     (x, np.array([[1], [0], [1]]), p)]:
            with self.assertRaises(ValueError):
                confirm(*args)
