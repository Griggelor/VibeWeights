"""Synthetic and analytic counterexamples to silent spectral fallbacks."""
from dataclasses import replace
import unittest

import numpy as np

from vibeweights.merge11bf2 import Change, frame, merge


def donor(x):
    w = np.array(x, dtype=np.float64)
    return Change(("bb",), tuple(tuple(range(n)) for n in w.shape), w)


class MergeTest(unittest.TestCase):
    def setUp(self):
        self.x = donor([[3, 0], [0, 0]])
        self.y = donor([[0, 0], [0, 1]])

    def test_decoupled_exact(self):
        # Energy 9:1, supply floor .88 * 9. Orthogonal frames need no rotation.
        for method, expected in (("tsv", [9, 1]), ("uniform", [5, 5]), ("desa", [7.92, 2.08])):
            result, info = merge([self.x, self.y], method)
            self.assertEqual(info["spectral"], 2)
            self.assertEqual(info["k"], 1)
            np.testing.assert_allclose(result, np.diag(np.sqrt(expected)), atol=1e-12)

    def test_orthogonal_frame_independent_gram(self):
        rng = np.random.default_rng(42)
        matrices = [rng.normal(size=(6, 8)) for _ in range(2)]
        pieces = [np.linalg.svd(a, full_matrices=False) for a in matrices]
        u = np.column_stack([a[:, :3] for a, _, _ in pieces])
        v = np.vstack(
            [b[:3] for _, _, b in pieces])
        s = np.concatenate([d[:3] for _, d, _ in pieces])

        def inverse_root(x):
            vals, axes = np.linalg.eigh(x)
            return (axes / np.sqrt(vals)) @ axes.T

        expected = u @ inverse_root(u.T @ u) @ np.diag(s) @ inverse_root(v @ v.T) @ v
        actual, _ = merge(list(map(donor, matrices)), "tsv")
        np.testing.assert_allclose(actual, expected, atol=1e-10)

    def test_misalignment(self):
        for bad in (replace(self.y, base=("other",)),
                    replace(self.y, axes=((1, 0), (0, 1))),
                    replace(self.y, axes=((0, 1), (1, 0)))):
            with self.assertRaisesRegex(ValueError, "misaligned"):
                merge([self.x, bad], "desa")

    def test_null_and_dependent(self):
        for factor in (1, -1, 0):
            with self.assertRaisesRegex(ValueError, "dependent|zero"):
                merge([self.x, donor(self.x.value * factor)], "desa")
        with self.assertRaisesRegex(ValueError, "no donors"):
            merge([], "desa")

    def test_fallback_is_visible(self):
        for reason, array in (("dimension", [[1, 2]]), ("vector", [1, 2])):
            x = donor(array)
            y = donor(x.value * 3)
            mean, info = merge([x, y], "desa")
            np.testing.assert_array_equal(mean, x.value * 2)
            self.assertEqual(info, dict(path=reason, spectral=0))

    def test_invalid_and_extreme(self):
        for value in (np.nan, np.inf, -np.inf):
            with self.assertRaisesRegex(ValueError, "finite"):
                merge([donor([[1, 0], [0, value]]), self.y], "desa")
        with self.assertRaisesRegex(ValueError, "energy ratio"):
            merge([self.x, donor(self.y.value * 1e-30)], "desa")
        for scale in (1e-120, 1e120):
            actual, _ = merge([donor(d.value * scale) for d in (self.x, self.y)], "desa")
            np.testing.assert_allclose(actual / scale, np.diag(np.sqrt([7.92, 2.08])))

    def test_bad_allocations(self):
        shared = frame([self.x, self.y])
        for plan in ([-1, 2], [np.nan, 0], [.5], [0, 0]):
            with self.assertRaisesRegex(ValueError, "allocation"):
                shared.render(plan)

    def test_only_null_directions_change(self):
        # Two exact SVDs of the same rank-one donor. Its active vectors never move.
        from unittest.mock import patch

        eye = np.eye(4)
        x, y = donor(np.diag([1., 0, 0, 0])), donor(np.diag([0., 1, 0, 0]))
        singular = np.array([1., 0, 0, 0])
        svd = np.linalg.svd

        def run(rotate, compact):
            def decomposition(matrix, **options):
                if np.array_equal(matrix, x.value):
                    u = eye[:, [0, 2, 1, 3]]
                    if rotate:
                        u[:, 1:3] = u[:, 1:3] @ np.array([[1., -1], [1., 1]]) / np.sqrt(2)
                elif np.array_equal(matrix, y.value):
                    u = eye[:, [1, 3, 0, 2]]
                else:
                    return svd(matrix, **options)
                np.testing.assert_array_equal((u * singular) @ u.T, matrix)
                return u, singular, u.T

            with patch.object(np.linalg, "svd", side_effect=decomposition):
                return merge([x, y], "desa", compact)[0]

        self.assertGreater(np.linalg.norm(run(True, False) - run(False, False)), .1)
        np.testing.assert_array_equal(run(True, True), run(False, True))
