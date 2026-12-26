import unittest

import numpy as np
from vibeweights import routing11bt as rt
from shrink11bu import check


class Covariance(unittest.TestCase):
    def test_candidate_halves_only_off_diagonal(self):
        x = np.random.default_rng(4113).normal(size=(200, 480))
        gate = np.zeros(481)
        gate[-1] = 1
        data = rt.fit("full", x[:160], x[160:], gate, shrink=True)
        s = np.frombuffer(data[:-4], '<f2').astype(float)
        factor = np.zeros((60, 60))
        factor[np.tril_indices(60)] = s[60:]
        cov = np.cov(x[:160, -60:].T)
        expected = cov/2
        np.fill_diagonal(expected, np.diag(cov) + .05*np.diag(cov).mean())
        np.testing.assert_allclose(np.linalg.inv(factor.T @ factor), expected, atol=.002)
        self.assertNotEqual(data, rt.fit("full", x[:160], x[160:], gate))
        for mode in ('bias', 'diagonal'):
            self.assertEqual(rt.fit(mode, x[:160], x[160:], gate, shrink=True),
                             rt.fit(mode, x[:160], x[160:], gate))

    def test_damaged_control_cannot_pass(self):
        import copy
        row = dict(seed=27780, steps=6, arms={m: dict(sha256='x', counts=[1], bytes=1)
                                           for m in ('frozen', 'bo', 'bias', 'diagonal')})
        source = dict(rows=[copy.deepcopy(row)])
        check([row], source)
        row['arms']['diagonal']['counts'] = [0]
        with self.assertRaises(ValueError):
            check([row], source)
