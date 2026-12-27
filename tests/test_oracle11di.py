"""Analytic short prefixes for the independent dense attention reference."""
import math
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from oracle11di import reference


def _fixture(heads=1, kv=1):
    cfg = dict(hc_count=2, hidden_size=1, hc_lowrank=1, rms_norm_eps=1.,
               num_attention_heads=heads, num_key_value_heads=kv, head_dim=8,
               rope_parameters=dict(partial_rotary_factor=.5, rope_theta=16))
    weights = {}
    for prefix in ('attn_hyper_connection.', 'mlp_hyper_connection.'):
        weights[prefix+'hc_norm.weight'] = np.zeros(2)
        weights[prefix+'input_mix_weight_down.weight'] = np.zeros((1, 2))
        weights[prefix+'input_mix_weight_up.weight'] = np.zeros((2, 1))
        weights[prefix+'block_inject_weight.weight'] = np.zeros((2, 2))
    weights['mlp_hyper_connection.block_inject_weight.weight'] = np.eye(2)
    for field, shape in (('q_proj', (16*heads, 1)), ('k_proj', (8*kv, 1)),
                         ('v_proj', (8*kv, 1)), ('o_proj', (1, 8*heads)),
                         ('q_norm', (8,)), ('k_norm', (8,))):
        weights['self_attn.'+field+'.weight'] = np.zeros(shape)
    return cfg, weights


class DenseOracle(unittest.TestCase):
    def test_two_positions_hand_computed_rotation_tail_gate_and_residual(self):
        cfg, w = _fixture()
        # The input mixer maps +/-1 to +/-1/(2 sqrt(2)). Cancel that factor.
        scale = 2*math.sqrt(2)
        w['self_attn.q_proj.weight'][[1, 4], 0] = scale
        w['self_attn.k_proj.weight'][[3, 4], 0] = scale
        w['self_attn.q_norm.weight'][[1, 4]] = 1.
        w['self_attn.k_norm.weight'][3] = 2.
        w['self_attn.v_proj.weight'][0] = 2*scale
        w['self_attn.q_proj.weight'][8] = math.log(3)*scale
        w['self_attn.o_proj.weight'][0, 0] = 2.
        x = np.array([[[1.], [1.]], [[-1.], [-1.]]])
        actual = reference(x, w, cfg)
        # Pair (1,3) turns by 16^(-2/4) = 1/4. The real tail at 4 never rotates.
        # Both squared RMS denominators are 1+2/8. Q/K signs invert at position 1.
        denominator = 1.25*math.sqrt(8)
        previous_score = -(6*math.sin(.25)+2)/denominator
        self_score = 2/denominator
        previous = 1/(1+math.exp(self_score-previous_score))
        # Values +2,-2. Gate 3/4,1/4. Output projection doubles the gated sum.
        for i, (sign, branch) in enumerate(((1, 3.), (-1, 2*previous-1))):
            residual = sign + branch
            mlp = residual / (2*math.sqrt(1+residual**2))
            expected = dict(mixed=sign/scale, branch=branch, residual=residual,
                            mlp=mlp, inject=2/(1+math.exp(-mlp)))
            self.assertEqual(set(actual), set(expected))
            for stage, value in expected.items():
                self.assertEqual(actual[stage].dtype, np.float64)
                np.testing.assert_allclose(actual[stage][i], value, atol=1e-14, rtol=0.)

    def test_gate_is_interleaved_and_adjacent_queries_share_values(self):
        cfg, w = _fixture(heads=4, kv=2)
        scale = 2*math.sqrt(2)
        w['self_attn.v_proj.weight'][[0, 8], 0] = [4*scale, -8*scale]
        for h, odds in enumerate((1, 3, 1, 7)):
            w['self_attn.q_proj.weight'][16*h+8] = scale*math.log(odds)
        for h, expected in enumerate((2., 3., -4., -7.)):
            w['self_attn.o_proj.weight'].fill(0)
            w['self_attn.o_proj.weight'][0, h*8] = 1.
            actual = reference(np.ones((1, 2, 1)), w, cfg)
            self.assertAlmostEqual(actual['branch'].item(), expected, places=13)

    def test_prefix_independence_large_logits_and_length_limit(self):
        cfg, w = _fixture(heads=4, kv=2)
        rng = np.random.default_rng(42)
        for field in w:
            w[field] = rng.normal(size=w[field].shape).astype(np.float32)
        w['self_attn.q_norm.weight'] *= 1e5
        w['self_attn.k_norm.weight'] *= 1e5
        x = rng.normal(size=(129, 2, 1)).astype(np.float32)
        short = reference(x[:3], w, cfg)
        full = reference(x[:128], w, cfg)
        for name in full:
            self.assertTrue(np.isfinite(full[name]).all())
            np.testing.assert_allclose(full[name][:3], short[name], atol=1e-13, rtol=0.)
        with self.assertRaises(ValueError):
            reference(x, w, cfg)

    def test_incompatible_inputs(self):
        cfg, w = _fixture()
        x = np.ones((1, 2, 1))
        for bad in (x[:0], x[:, 0], np.full_like(x, np.nan)):
            with self.assertRaises(ValueError):
                reference(bad, w, cfg)
        for bad in (dict(num_key_value_heads=2), dict(rope_parameters=dict(
                partial_rotary_factor=.375, rope_theta=16)), dict(attention_bias=True)):
            with self.assertRaises(ValueError):
                reference(x, w, cfg | bad)
        for key in ('self_attn.q_proj.weight', 'self_attn.q_norm.weight', 'self_attn.v_proj.weight'):
            with self.assertRaises(ValueError):
                reference(x, w | {key: w[key][:-1]}, cfg)
