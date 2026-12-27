"""Structural DX identity and a control changing only the student's penalty."""
import unittest

import numpy as np

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
import native11dx as dx


def primal(x, y, penalty):
    # Independent augmented least squares, including for deficient designs.
    a = np.vstack((x, np.sqrt(penalty)*np.eye(x.shape[1])))
    b = np.vstack((y, np.zeros((x.shape[1], y.shape[1]))))
    return np.linalg.lstsq(a, b, rcond=None)[0]


class ProjectionIdentity(unittest.TestCase):
    def test_student_matches_local_for_arbitrary_donor_features(self):
        for seed, n, d, k in [(17, 7, 4, 9), (24, 4, 20, 2), (89, 11, 6, 40)]:
            with self.subTest(seed=seed):
                rng = np.random.default_rng(seed)
                x, z, y = [rng.normal(size=(n, 3, width)) for width in (d, k, 3)]
                for matrix in (x, z, y):
                    matrix -= matrix.mean(axis=1, keepdims=True)
                x[:, :, -1] = x[:, :, 0]
                z[:, :, 0] = x[:, :, 0]
                expected = primal(x.reshape(-1, d), y.reshape(-1, 3), 2)
                joint = np.concatenate((x, z), axis=2)
                w = dx.ridge(joint, y)
                correction = dx.ridge(x, z @ w[d:])
                self.assertGreater(np.linalg.norm(correction), 1e-4)
                np.testing.assert_allclose(w[:d]+correction, expected, rtol=0, atol=1e-12)

                keys = [f'key{i:02}' for i in range(d)]
                _, student = dx.learn(keys, {dx.MAIN: joint}, y, [])
                np.testing.assert_allclose([r[1:] for r in student.weights], expected,
                                           rtol=0, atol=5.1e-11)

    def test_changed_student_penalty_breaks_identity(self):
        # One centered channel shared by X and Z. X'X=2. Exact one-output
        # joint weights 1/3 each. Projection adds 1/6 at lambda 2, 1/9 at 4.
        x = np.array([[1.], [0.], [-1.]])
        y = x @ np.array([[1., -1., 0.]])
        joint = dx.ridge(np.column_stack((x, x)), y)
        contribution = x @ joint[1:]
        same = joint[:1]+primal(x, contribution, 2)
        changed = joint[:1]+primal(x, contribution, 4)
        np.testing.assert_allclose(same, [[.5, -.5, 0.]], atol=1e-14, rtol=0)
        np.testing.assert_allclose(changed, [[4/9, -4/9, 0.]], atol=1e-14, rtol=0)
        self.assertGreater(np.max(np.abs(changed-primal(x, y, 2))), .05)


if __name__ == '__main__':
    unittest.main()
