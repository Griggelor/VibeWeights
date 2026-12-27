"""Small closed forms and counterexamples for the PT11CY comparison path."""
import math
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from oracle11cy import _solve, reference


def fixture():
    cfg = dict(hc_count=2, hidden_size=1, hc_lowrank=1, rms_norm_eps=1.,
               layer_types=['linear_attention'], output_gate_type='sigmoid',
               linear_num_key_heads=1, linear_num_value_heads=1,
               linear_key_head_dim=2, linear_value_head_dim=1, linear_conv_kernel_dim=2)
    w = {}
    for prefix in ('attn_hyper_connection.', 'mlp_hyper_connection.'):
        w[prefix+'hc_norm.weight'] = np.zeros(2)
        w[prefix+'input_mix_weight_down.weight'] = np.zeros((1, 2))
        w[prefix+'input_mix_weight_up.weight'] = np.zeros((2, 1))
        w[prefix+'block_inject_weight.weight'] = np.zeros((2, 2))
    w['attn_hyper_connection.hc_norm.weight'] = np.array([1., -1.])
    w['mlp_hyper_connection.block_inject_weight.weight'] = np.eye(2)
    for name in ('a', 'b', 'z'):
        w['linear_attn.in_proj_'+name+'.weight'] = np.zeros((1, 1))
    w['linear_attn.A_log'] = np.array([math.log(2)])
    w['linear_attn.dt_bias'] = np.zeros(1)
    w['linear_attn.in_proj_qkv.weight'] = np.array([[.001], [0.], [.001], [0.], [1.]])
    w['linear_attn.conv1d.weight'] = np.tile([2., 1.], (5, 1))
    w['linear_attn.norm.weight'] = np.array([3.])
    w['linear_attn.out_proj.weight'] = np.array([[2.]])
    return cfg, w


class Oracle(unittest.TestCase):
    def test_closed_form_two_tokens(self):
        cfg, w = fixture()
        actual = reference([[3.], [-4.]], w, cfg)
        # One nonzero Q/K component, near epsilon. Decay = exp(-2 log 2).
        first, second = 1.5/math.sqrt(10), -2/math.sqrt(17)
        np.testing.assert_allclose(actual['mixed'][:, 0], [first, second], atol=1e-14, rtol=0.)

        def silu(t):
            return t / (1 + math.exp(-t))

        def key(t):
            a = silu(.001*t)
            return a / math.sqrt(a*a + 1e-6)

        a, b = first, second + 2*first
        old = .5 * key(a) * silu(a)
        new = old/4 * (1 - .5*key(b)**2) + .5 * key(b) * silu(b)
        for t, (state, conv, x) in enumerate(((old, a, 3.), (new, b, -4.))):
            y = state * key(conv) / math.sqrt(2)
            branch = 3*y / math.sqrt(y*y + 1)
            residual = x + branch
            mixed = .5 * residual / math.sqrt(residual**2 + 1)
            for name, value in [('branch', branch), ('residual', residual), ('mlp', mixed),
                                ('inject', 2/(1 + math.exp(-mixed)))]:
                np.testing.assert_allclose(actual[name][t], value, atol=1e-14, rtol=0.)

    def test_adjacent_values_share_one_key(self):
        cfg, w = fixture()
        cfg.update(linear_num_key_heads=2, linear_num_value_heads=4)
        # Only the first query/key pair is live. Select each output separately.
        w['linear_attn.in_proj_qkv.weight'] = np.array(
            [1., 0., 0., 0., 1., 0., 0., 0., 1., 1., 1., 1.])[:, None]
        w['linear_attn.conv1d.weight'] = np.ones((12, 2))
        for name in ('a', 'b', 'z'):
            w['linear_attn.in_proj_'+name+'.weight'] = np.zeros((4, 1))
        for name in ('A_log', 'dt_bias'):
            w['linear_attn.'+name] = np.zeros(4)
        outputs = []
        for pick in np.eye(4):
            w['linear_attn.out_proj.weight'] = pick[None, :]
            outputs.append(reference([[2.]], w, cfg)['branch'].item())
        self.assertGreater(outputs[0], 0.)
        self.assertEqual(outputs, [outputs[0], outputs[0], 0., 0.])

    def test_multihead_causality_and_layout(self):
        cfg, w = fixture()
        cfg.update(linear_num_key_heads=2, linear_num_value_heads=4)
        w['linear_attn.in_proj_qkv.weight'] = np.arange(12.).reshape(12, 1)
        w['linear_attn.conv1d.weight'] = np.tile([2., 1.], (12, 1, 1))
        for name in ('a', 'b', 'z'):
            w['linear_attn.in_proj_'+name+'.weight'] = np.arange(4.).reshape(4, 1)
        for name in ('A_log', 'dt_bias'):
            w['linear_attn.'+name] = np.arange(4.)
        w['linear_attn.out_proj.weight'] = np.ones((1, 4))
        x = [[1.], [-2.], [0.], [1.]]
        longer = reference(x, w, cfg)
        w['linear_attn.conv1d.weight'] = w['linear_attn.conv1d.weight'].transpose(0, 2, 1)
        for key, stage in reference(x[:3], w, cfg).items():
            np.testing.assert_allclose(stage, longer[key][:3], atol=1e-14, rtol=0.)
        self.assertNotEqual(longer['branch'][0, 0], longer['branch'][-1, 0])

    def test_orthogonal_keys_recall_and_forget(self):
        # Orthogonal current keys leave the other coordinate intact until reset.
        k = np.array([[1., 0.], [0., 1.], [1., 0.], [0., 1.]])
        v = np.array([[2., 4.], [1., 3.], [9., -2.], [-3., -1.]])
        actual = _solve(k[:, ::-1], k, v, np.array([0., .5, .25, 0.]), np.ones(4))
        np.testing.assert_array_equal(actual, [[0., 0.], [1., 2.], [.25, .75], [0., 0.]])

    def test_ple_streams_and_mixing(self):
        cfg, w = fixture()
        cfg['ple_layer_ids'] = [1]
        with self.assertRaisesRegex(ValueError, 'PLE'):
            reference([[1.]], w, cfg)
        w['attn_hyper_connection.input_mix_weight_down.weight'] = np.array([[2., 0.]])
        w['attn_hyper_connection.input_mix_weight_up.weight'] = np.array([[3.], [0.]])
        actual = reference([[[1.], [3.]]], w, cfg)
        low = math.sqrt(2) / (1 + math.exp(-math.sqrt(2)))
        self.assertAlmostEqual(actual['mixed'][0, 0], math.sqrt(.5)/(1 + math.exp(-3*low)))
        self.assertAlmostEqual(np.diff(actual['residual'][0, :, 0])[0], 2.)

    def test_invalid_inputs(self):
        cfg, w = fixture()
        for bad in ([], [[np.inf]], [[1., 2.]], [[[1.]]]):
            with self.assertRaises(ValueError):
                reference(bad, w, cfg)
        for name, bad in [('linear_attn.conv1d.weight', np.ones((2, 5))),
                          ('linear_attn.norm.weight', np.array([np.nan])),
                          ('linear_attn.A_log', np.array(0.))]:
            with self.assertRaises(ValueError):
                reference([[1.]], {**w, name: bad}, cfg)
