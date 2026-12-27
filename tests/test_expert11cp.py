import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from vibeweights.relay11br import affine
from vibeweights.environment import Environment, Limits, Signal
from vibeweights import expert11cp as cp


def heads():
    a, b = np.eye(2048, 2, dtype=np.float32).T
    return {'a': (np.column_stack((a, b)), np.array([3., 1.])),
            'b': ((a - 3*b)[:, None], np.array([-1.]))}


class ExpertTests(unittest.TestCase):
    def setUp(self):
        self.x = np.zeros((4, 2048), np.float32)
        self.x[:, :2] = [[1, 2], [3, 5], [-3, 1], [6, 8]]
        self.requests = {'a': np.array([True, True, False, False]),
                         'b': np.array([True, False, True, False])}
        self.calls = []

    def transform(self, x):
        self.calls.append(x.copy())
        x[:, :2] *= 2
        return x

    def test_selective_work_ownership_and_permutation(self):
        h = heads()
        expert = cp.Expert('k', self.transform, h)
        h['a'][0][:] = 0
        h['b'][1][:] = 777
        original = self.x.copy()
        scores, work = expert.evaluate(self.x, self.requests)
        self.assertEqual(work, cp.Work(1, 3, 4))
        np.testing.assert_array_equal(self.calls[0], original[:3])
        np.testing.assert_array_equal(self.x, original)
        np.testing.assert_array_equal(scores['a'], [[5, 5], [9, 11]])
        np.testing.assert_array_equal(scores['b'], [[-11], [-13]])
        perm = [3, 2, 1, 0]
        reversed_scores, _ = expert.evaluate(self.x[perm], {k: v[perm] for k, v in self.requests.items()})
        for name in scores:
            np.testing.assert_array_equal(scores[name], reversed_scores[name][::-1])

    def test_compare_counts_real_invocations_and_inactive_rows(self):
        result = cp.compare(self.transform, self.x, heads(), self.requests)
        self.assertEqual([len(x) for x in self.calls], [3, 4, 2, 2])
        self.assertEqual(result['separate'], dict(head_rows=4, kernel_rows=4, kernel_calls=2))
        self.assertEqual(result['shared'], dict(head_rows=4, kernel_rows=3, kernel_calls=1))
        self.assertEqual(result['max_abs_difference'], 0)
        self.assertEqual(result['dense_shared'], dict(head_rows=4, kernel_rows=4, kernel_calls=1))
        self.assertEqual(result['max_abs_vs_dense'], 0)
        self.assertEqual(result['max_abs_vs_identity'], 6)
        self.assertEqual(json.loads(json.dumps(result, allow_nan=False)), result)

    def test_all_request_subsets_without_silent_dense_evaluation(self):
        for bits in range(256):
            masks = {k: np.array([bool(bits & (1 << (4*i+j))) for j in range(4)])
                     for i, k in enumerate(('a', 'b'))}
            self.calls.clear()
            result = cp.compare(self.transform, self.x, heads(), masks)
            wanted = (bits & 15) | (bits >> 4)
            self.assertEqual(result['shared']['kernel_rows'], wanted.bit_count())
            self.assertEqual(result['separate']['kernel_rows'], bits.bit_count())
            self.assertEqual(sum(map(len, self.calls)), 4 + bits.bit_count() + wanted.bit_count())
            self.assertEqual(result['dense_shared']['kernel_rows'], 4)
            self.assertEqual(result['max_abs_difference'], 0 if bits else None)

    def test_existing_relay_readouts_on_unseen_combinations(self):
        # Private heads learned on axis examples, operated on held-out mixtures.
        train = np.eye(2048, dtype=np.float32)[:2]
        train = np.vstack([train, -train])
        heads = {str(i): affine(train, np.column_stack((train[:, i], -train[:, i])))
                 for i in range(2)}
        expert = cp.Expert('identity', lambda x: x, heads)
        requests = {k: np.ones(4, bool) for k in heads}
        baseline, _ = expert.evaluate(self.x, requests)
        changed, _ = cp.Expert('negate', lambda x: -x, heads).evaluate(self.x, requests)
        for k in heads:
            np.testing.assert_array_equal(baseline[k].argmax(1), self.x[:, int(k)] < 0)
            np.testing.assert_array_equal(changed[k].argmax(1), self.x[:, int(k)] > 0)

    def test_different_batch_dependencies_are_visible(self):
        result = cp.compare(lambda x: x + len(x), self.x, heads(), self.requests)
        self.assertGreater(result['max_abs_difference'], 0)

    def test_invalid_states_heads_and_masks_fail_before_execution(self):
        for bad in (self.x[:, :2], self.x.astype(float), self.x[:0], np.full_like(self.x, np.inf)):
            with self.assertRaises(ValueError):
                cp.compare(self.transform, bad)
        for mask in ({}, {'a': np.ones(4), 'b': self.requests['b']},
                     {**self.requests, 'a': np.ones(5, bool)}):
            with self.assertRaises(ValueError):
                cp.compare(self.transform, self.x, heads(), mask)
        for h in ({}, {'': heads()['b']}, {'a': (np.zeros((1, 1)), np.zeros(1))},
                  {'a': (np.zeros((2048, 1)), np.array([np.nan]))}):
            with self.assertRaises(ValueError):
                cp.Expert('k', self.transform, h)
        self.assertFalse(self.calls)

    def test_bad_kernel_never_falls_back(self):
        for bad in (lambda x: x[:-1], lambda x: x.astype(float), lambda x: x.T,
                    lambda x: np.full_like(x, np.nan)):
            with self.assertRaises(ValueError):
                cp.compare(bad, self.x)

    def test_environment_success_ablation_and_wrong_second_head(self):
        x = self.x[0]
        report = cp.verify_environment(self.transform, x, 2*x)
        self.assertEqual(len(self.calls), 3)
        self.assertEqual(report['separate']['steps'], 2)
        self.assertEqual(report['shared']['steps'], 1)
        self.assertEqual(report['removed']['status'], 'STAGNATION')
        self.assertIsNone(report['removed']['max_error'])
        with self.assertRaises(ValueError):
            cp.verify_environment(self.transform, x, x)
        # Keep the goal projections constant. Only the other readout should fail.
        left = cp.probes()['left'][0][:3].astype(float)
        changed = 2*x
        changed[:3] += 100 * np.cross(left[:, 0], left[:, 1])
        with self.assertRaises(ValueError):
            cp.verify_environment(self.transform, x, changed)

    def test_environment_scope_rejection_probes_and_budget(self):
        e = cp.Expert('one', self.transform, heads(), scope='private:one')
        key = ('private:one', 'cp.out.a')
        state = Signal('private:one', cp.INPUT, tuple(self.x[0].tolist()))
        request = Signal('private:one', 'cp.ask.a', (1,))
        other = Signal('private:two', 'cp.ask.a', (1,))
        env = Environment([e], {key: lambda snap, y: y == (5, 5)})
        for inputs in ([state, other], [request], [state]):
            result = env.run(inputs, key, limits=Limits(probes=1))
            self.assertEqual(result['status'], 'STAGNATION')
            self.assertFalse(result['hypotheses'])
            self.assertFalse(result['faults'])
        self.assertFalse(self.calls)
        rejected = Environment([e], {}).run([state, request], key)
        self.assertIsNone(rejected['value'])
        self.assertEqual(len(rejected['hypotheses']), 1)
        self.assertEqual(rejected['hypotheses'][0]['source'], 'one')
        self.assertEqual(env.run([state, request], key)['value'], [5, 5])
        self.assertEqual(env.run([state, request], key, limits=Limits(rounds=1))['status'], 'BUDGET')
        faulty = env.run([Signal('private:one', cp.INPUT, (0,)), request], key)
        self.assertTrue(faulty['faults'])
        self.assertFalse(faulty['hypotheses'])

    def test_restart_no_torch_or_donor_files(self):
        source = str(Path(cp.__file__).resolve().parents[1])
        code = """
import sys, json, numpy as np
sys.path.insert(0, sys.argv[1])
from vibeweights.expert11cp import verify_environment
x = np.arange(2048, dtype=np.float32) / 2048
print(json.dumps(verify_environment(lambda a: -a, x, -x)))
assert not {'torch', 'transformers', 'mlx', 'vibeweights.qwen11az'}.intersection(sys.modules)
"""
        with tempfile.TemporaryDirectory() as root:
            data = subprocess.check_output([sys.executable, '-I', '-c', code, source],
                                           cwd=root, timeout=30)
        self.assertEqual(json.loads(data)['shared']['published'], 2)


class FoldTests(unittest.TestCase):
    def test_fold_nonsymmetric_different_factors_unchanged_base_and_bias(self):
        rng = np.random.default_rng(38)
        left = rng.normal(size=(2048, 4)).astype('f') / 8
        right = rng.normal(size=(4, 2048)).astype('f') / 9
        x = rng.normal(size=(5, 2048))
        old = heads()
        new = cp.fold(old, left, right, -0.5)
        reference = x - 0.5 * (x @ left) @ right
        left[:] = right[:] = 0
        for k, (w, bias) in heads().items():
            np.testing.assert_array_equal(old[k][0], w)
            np.testing.assert_array_equal(old[k][1], bias)
            self.assertEqual(new[k][0].dtype, np.float64)
            self.assertFalse(new[k][0].flags.writeable)
            np.testing.assert_allclose(x @ new[k][0] + new[k][1], reference @ w + bias,
                                       rtol=1e-12, atol=1e-12)

    def test_fold_rejects_bad_rank_or_nonfinite(self):
        a = np.zeros((2048, 1))
        for left, right, scale in [(a, a, 1), (a, a.T, np.nan), (a, a.T, True),
                                   (a, np.full_like(a.T, np.inf), 1), (a[:0], a.T, 1)]:
            with self.assertRaises(ValueError):
                cp.fold(heads(), left, right, scale)
