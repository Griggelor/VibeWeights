"""Numerical controls and process-level DX replay with a synthetic block only."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import native11dx as dx


ROOT = Path(__file__).resolve().parents[1]
# Use arbitrary independent deterministic token matrices instead of donor files.
STUB = """
from contextlib import contextmanager
from hashlib import sha256
import numpy as np
import features11dx
import native11dx as dx

class Stub:
    def __init__(self):
        self.stats = dict(calls=0, routed_macs=0)

    def inputs(self, text, names, verb):
        assert names == ('Amy','Ben','Clem') and verb == 'helps'
        assert [w for w in text.split() if w in names] == list(names)
        rng = np.random.default_rng(int(sha256(text.encode()).hexdigest()[:12],16))
        return rng.standard_normal((3,4096))

    def __call__(self, *args):
        self.stats['calls'] += 1
        self.stats['routed_macs'] += 7
        return np.cumsum(self.inputs(*args),axis=0)

@contextmanager
def synthetic(root):
    yield Stub()

features11dx.features = synthetic
dx.main()
"""


class Native(unittest.TestCase):
    def test_energy_centering_and_training_only_controls(self):
        rng = np.random.default_rng(42)
        local, block, raw = [rng.normal(size=(6, 3, d)) for d in (3, 5, 5)]
        local -= local.mean(axis=1, keepdims=True)
        arms = dx.variants(local, block, raw, 4)
        self.assertEqual(len(arms), 6)
        for key, x in arms.items():
            np.testing.assert_allclose(x.sum(axis=1), 0, atol=1e-13)
            relative = 1 if key in ('local', 'r2') else 2
            self.assertAlmostEqual(np.linalg.norm(x[:4])**2,
                                   relative*np.linalg.norm(local[:4])**2)
        shifted = arms['local_shifted'][:, :, 3:]
        np.testing.assert_array_equal(shifted[:4], arms['r2'][:4, [2, 0, 1]])
        np.testing.assert_array_equal(shifted[4:], arms['r2'][4:])
        for x in (local, block, raw):
            x[4:] *= 10000
        again = dx.variants(local, block, raw, 4)
        for key, value in arms.items():
            np.testing.assert_array_equal(again[key][:4], value[:4])
        with self.assertRaises(ValueError):
            dx.variants(local, np.zeros_like(block), raw, 4)

    def test_distilled_coefficients_against_primal_solution(self):
        rng = np.random.default_rng(18)
        x = rng.normal(size=(4, 3, 5))
        y = rng.normal(size=(3, 3, 3))
        frame = dx.Frame(('Fia', 'Leo', 'Tex'), 'greets', ('#', '*', '#', 'by', '#'))
        _, student = dx.learn(['after', 'before'], {'local_r2': x}, y, [frame])
        a = x[:3].reshape(-1, 5)
        beta = np.linalg.solve(a.T @ a+2*np.eye(5), a.T @ y.reshape(-1, 3))
        local = a[:, :2]
        correction = np.linalg.solve(local.T @ local+2*np.eye(2),
                                     local.T @ a[:, 2:] @ beta[2:])
        np.testing.assert_allclose([r[1:] for r in student.weights], beta[:2]+correction,
                                   rtol=0, atol=5.1e-11)

    def test_cost_block_and_strict_advantage(self):
        frame = dx.Frame(('Fia', 'Leo', 'Tex'), 'greets', ('perhaps', '#', '*', '#', 'by', '#'))
        self.assertEqual(dx.decisions([np.eye(3)], [frame]), [None])
        outcome = dx.score([1, 2, None], [1, 1, 1])
        self.assertEqual(outcome['cost'], 6)
        self.assertFalse(dx.improves(outcome, [outcome]))
        self.assertFalse(dx.improves(outcome, [dict(correct=0, wrong=0)]))
        self.assertTrue(dx.improves(outcome, [dict(correct=0, wrong=1)]))

    def test_cli_with_real_du_templates_and_synthetic_weights(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            front, out = folder/'detached', folder/'dx'
            front.mkdir()
            env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1',
                       PYTHONPATH=os.pathsep.join(str(ROOT/p) for p in ('src', 'scripts')))

            def run(stage, fail=None):
                command = (['-c', STUB] if stage != 'verify'
                           else [str(ROOT/'scripts/native11dx.py')])
                result = subprocess.run([sys.executable, *command, stage, '--front', str(front),
                                         '--out', str(out)], cwd=work, env=env, timeout=60,
                                        capture_output=True, text=True)
                if fail:
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(fail, result.stderr)
                else:
                    self.assertEqual(result.returncode, 0, result.stderr)
                return result.stdout

            self.assertIn('VWRESULT report ', run('run'))
            raw = (out/'native.json').read_bytes()
            report = json.loads(raw)
            self.assertEqual(report['work'], dict(calls=72, routed_macs=504))
            self.assertEqual(report['local'], dx.du.PINS['context'])
            for group in report['results'].values():
                self.assertEqual(len(group), 7)
                for row in group.values():
                    self.assertEqual(row['correct']+row['wrong']+row['skipped'], 12)
                    self.assertEqual(row['cost'], row['skipped']+5*row['wrong'])
            self.assertIn('VWRESULT replay '+sha256(raw).hexdigest(), run('replay'))
            run('verify', 'clean process')
            front.rmdir()
            self.assertIn('VWVERIFY report ', run('verify'))
            pin = sha256((out/'verified.json').read_bytes()).hexdigest()
            self.assertIn('VWVERIFY replay '+pin, run('verify'))
            with (out/'distilled.du').open('ab') as f:
                f.write(b' ')
            run('verify', 'unverified head')


if __name__ == '__main__':
    unittest.main()
