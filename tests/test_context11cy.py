"""Offline R2 layer zero regressions. Independent FP64 solve and bit writer."""
from itertools import product
from pathlib import Path
import sys
import unittest

import numpy as np

from vibeweights.context11cy import context, unpack

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from oracle11cy import reference


def fixture(nk=2, nv=4, gate="sigmoid"):
    rng = np.random.default_rng(855)
    c, d, r, dk, dv, kernel = 4, 32, 8, 8, 4, 4
    cfg = dict(hc_count=c, hidden_size=d, hc_lowrank=r, linear_num_key_heads=nk,
               linear_num_value_heads=nv, linear_key_head_dim=dk, linear_value_head_dim=dv,
               linear_conv_kernel_dim=kernel, rms_norm_eps=1e-6, layer_types=["linear_attention"],
               output_gate_type=gate, hidden_act="silu", ple_layer_ids=[2])

    def sample(*shape):
        return rng.normal(size=shape).astype(np.float32)

    weights = {}
    for kind in ("attn", "mlp"):
        prefix = kind + "_hyper_connection."
        weights[prefix + "hc_norm.weight"] = .1 * sample(c*d)
        weights[prefix + "input_mix_weight_down.weight"] = .2 * sample(r, c*d)
        weights[prefix + "input_mix_weight_up.weight"] = .4 * sample(c*d, r)
        weights[prefix + "block_inject_weight.weight"] = .3 * sample(c, c*d)
    p = "linear_attn."
    channels = 2*nk*dk + nv*dv
    for name, size in (("qkv", channels), ("a", nv), ("b", nv), ("z", nv*dv)):
        weights[p + "in_proj_" + name + ".weight"] = .25 * sample(size, d)
    weights[p + "conv1d.weight"] = sample(channels, kernel, 1)
    weights[p + "norm.weight"] = 1 + .2 * sample(dv)
    weights[p + "out_proj.weight"] = .25 * sample(d, nv*dv)
    weights[p + "A_log"] = np.linspace(-2, .5, nv, dtype=np.float32)
    weights[p + "dt_bias"] = sample(nv)
    return sample(3, 9, c, d), weights, cfg


def pack(values, bits):
    # Serialize a complete row as one integer. No per-word boundary logic.
    rows = []
    for row in values:
        number = sum(int(value) << (i * bits) for i, value in enumerate(row))
        rows.append(number.to_bytes(len(row) * bits // 8, "little"))
    return np.frombuffer(b"".join(rows), dtype="<u4").reshape(len(rows), -1)


class Context(unittest.TestCase):
    def test_intermediate_stages_against_independent_solve(self):
        for nk, nv, gate in ((2, 4, "sigmoid"), (2, 2, "silu")):
            x, weights, cfg = fixture(nk, nv, gate)
            original = x.copy()
            branches = []
            for history, recurrent in product((True, False), repeat=2):
                with self.subTest(nk=nk, nv=nv, gate=gate, history=history, recurrent=recurrent):
                    # Alter the oracle's parameters rather than mirror the runtime switches.
                    check = {k: v.copy() for k, v in weights.items()}
                    if not history:
                        check["linear_attn.conv1d.weight"][:, :-1] = 0
                    if not recurrent:
                        # exp(-dt * exp(A_log)) rounds to zero for all heads.
                        check["linear_attn.dt_bias"][:] = 1e5
                    expected = [reference(seq, check, cfg) for seq in original]
                    got = context(x, weights, cfg, history=history, recurrent=recurrent)
                    np.testing.assert_array_equal(x, original)
                    self.assertEqual(set(got), set(expected[0]))
                    for key, result in got.items():
                        want = np.stack([seq[key] for seq in expected])
                        np.testing.assert_allclose(result, want, atol=3e-5, rtol=3e-5, err_msg=key)
                    for other in branches:
                        self.assertGreater(np.max(np.abs(got["branch"] - other)), .001)
                    branches.append(got["branch"].copy())

    def test_causal_batch_and_reset(self):
        x, weights, cfg = fixture()
        whole = context(x, weights, cfg)
        changed = x.copy()
        changed[0] = 0
        changed[1, 3:] *= -5
        after = context(changed, weights, cfg)
        prefix = context(x[1:2, :3], weights, cfg)
        local = context(x, weights, cfg, history=False, recurrent=False)
        single = context(x.reshape(-1, 1, 4, 32), weights, cfg)
        for key in whole:
            np.testing.assert_allclose(after[key][2], whole[key][2], atol=1e-6)
            np.testing.assert_allclose(after[key][1, :3], whole[key][1, :3], atol=1e-6)
            np.testing.assert_allclose(prefix[key][0], whole[key][1, :3], atol=3e-5)
            np.testing.assert_allclose(local[key], single[key].reshape(local[key].shape), atol=3e-5)
            self.assertTrue(np.all(np.isfinite(after[key])))
        self.assertGreater(np.max(np.abs(after["branch"][1, 3:] - whole["branch"][1, 3:])), .01)

    def test_reject_bad_streams(self):
        x, weights, cfg = fixture()
        for bad in (x[:, :0], x[:, :, :1], x[:, :, :, :-1], x * np.nan, x.astype(float)):
            with self.assertRaises(ValueError):
                context(bad, weights, cfg)

    def test_reject_wrong_layer_and_silent_saturation(self):
        x, weights, cfg = fixture()
        with self.subTest("layer"), self.assertRaises(ValueError):
            context(x, weights, dict(cfg, layer_types=["full_attention"]))
        for name in ("linear_attn.A_log", "linear_attn.dt_bias"):
            # Infinite rates still yield apparently finite outputs via exp(-inf).
            bad = weights[name].copy()
            bad[0] = np.inf
            with self.subTest(name=name), self.assertRaises(ValueError):
                context(x, {**weights, name: bad}, cfg)

    def test_cross_word_and_group_boundaries(self):
        rng = np.random.default_rng(611)
        scale = np.array([[.25, .125, -.5], [2, 1, .0625]], dtype=np.float32)
        bias = np.array([[-3, 2, 5], [7, -9, 0]], dtype=np.float32)
        for bits in (5, 6, 8):
            with self.subTest(bits=bits):
                codes = rng.integers(1 << bits, size=(2, 192), dtype=np.uint32)
                codes[:, [0, 64, 128]] = 0
                codes[:, [63, 127, 191]] = (1 << bits) - 1
                expected = codes * scale.repeat(64, axis=1) + bias.repeat(64, axis=1)
                got = unpack(pack(codes, bits), scale, bias, bits, 64)
                self.assertEqual(got.dtype, np.float32)
                np.testing.assert_array_equal(got, expected)

    def test_partial_last_block_noncontiguous(self):
        # Last row lies beyond the 256-row decoding tile.
        codes = np.arange(257 * 64, dtype=np.uint32).reshape(257, 64) % 31
        words = pack(codes, 5)
        padded = np.repeat(words, 2, axis=1)
        bias = np.arange(257, dtype=np.float32)[:, None]
        result = unpack(padded[:, ::2], np.ones_like(bias), bias, 5, 64)
        np.testing.assert_array_equal(result, codes + bias)

    def test_reject_bad_quantization(self):
        w = np.zeros((2, 10), dtype=np.uint32)
        s = np.ones((2, 1), dtype=np.float32)
        for data, scales, biases, bits, group in (
                (w[:, :-1], s, s, 5, 64), (w.astype(np.float32), s, s, 5, 64),
                (w, s[:1], s, 5, 64), (w, s, s[:1], 5, 64), (w, s, s, 0, 64),
                (w, s, s, 5, 0), (w, s * np.nan, s, 5, 64), (w, s, s * np.inf, 5, 64)):
            with self.assertRaises(ValueError):
                unpack(data, scales, biases, bits, group)


if __name__ == "__main__":
    unittest.main()
