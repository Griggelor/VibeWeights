"""Independent dense oracle starts from the values before nibble packing."""
import unittest

import numpy as np

from vibeweights.moe11co import PackedMoE


def sample(mode="nofallback"):
    rng = np.random.default_rng(60071)
    fmt = dict(bits=4, group_size=32, mode="affine")
    meta = dict(format="cale_standalone_mlx_v1", moe_bits=4,
                spec=dict(routed_mode=mode, top_k_live=2, bits_routed=6),
                layers={"L03": dict(n_buckets=2, gu_fmt=fmt.copy(), dn_fmt=fmt.copy())})
    t = {"L03.live_r_mask": np.array([1, 0, 1, 1], np.uint8),
         "L03.bias": rng.normal(size=(4, 64)).astype(np.float16)}
    dense = {}
    for i, (experts, width) in enumerate([([3, 0], 32), ([2], 64)]):
        prefix = f"L03.b{i}."
        slots = len(experts) + 1
        remap = t[prefix + "remap"] = np.full(4, slots - 1, np.uint32)
        active = t[prefix + "active"] = np.zeros((slots, width), bool)
        matrices = []
        for field, rows, cols in (("gu", 2 * width, 64), ("dn", 64, width)):
            key = prefix + field
            codes = rng.integers(0, 16, (slots, rows, cols), dtype=np.uint8)
            octets = codes[..., ::2] + codes[..., 1::2] * 16
            t[key + ".weight"] = octets.view("<u4")
            shape = (slots, rows, cols // 32)
            scales = t[key + ".scales"] = rng.uniform(-0.02, 0.02, shape).astype(np.float16)
            offsets = t[key + ".biases"] = rng.uniform(-0.1, 0.1, shape).astype(np.float32)
            matrices.append(codes.astype(float) * scales.repeat(32, -1) + offsets.repeat(32, -1))
        for slot, eid in enumerate(experts):
            remap[eid] = slot
            # Deliberately nonzero padded weights. Oracle removes those dimensions.
            active[slot, :width - 7 - slot] = True
            used = np.flatnonzero(active[slot])
            dense[eid] = (matrices[0][slot, used], matrices[0][slot, width + used],
                          matrices[1][slot][:, used], t["L03.bias"][eid].astype(float))
    return t, meta, dense


def dense_output(x, expert):
    gate, up, down, bias = expert
    g = x @ gate.T
    return ((g / (1 + np.exp(-g))) * (x @ up.T)) @ down.T + bias


class PackedTests(unittest.TestCase):
    def setUp(self):
        self.x = np.random.default_rng(89).normal(size=(2, 19, 64)).astype(np.float32)
        self.t, self.meta, self.oracle = sample()

    def block(self):
        return PackedMoE(self.t, self.meta, 3, 64)

    def test_dense_oracle_with_two_buckets_multiple_groups_and_immutable_snapshot(self):
        block = self.block()
        self.assertEqual(block.live_ids, (0, 2, 3))
        self.t["L03.b0.gu.weight"].fill(0)
        self.t["L03.b1.dn.biases"].fill(100)
        self.t["L03.bias"].fill(0)
        self.t["L03.b0.active"].fill(False)
        for eid, dense in self.oracle.items():
            np.testing.assert_allclose(block.expert(self.x, eid), dense_output(self.x, dense),
                                       atol=3e-6, rtol=3e-6)

    def test_relevant_nibble_mutation_changes_result_but_padding_is_inert(self):
        y = self.block().expert(self.x, 3)
        w = self.t["L03.b0.gu.weight"]
        w[0, 28, 0] ^= 15
        np.testing.assert_array_equal(y, self.block().expert(self.x, 3))
        w[0, 0, 0] ^= 15
        self.assertGreater(np.max(abs(y - self.block().expert(self.x, 3))), 1e-4)

    def test_routing_modes_compare_to_hand_derived_masses(self):
        # Teacher picks dead ID 1 then 2. Live top two are 2, 3.
        logits = np.broadcast_to(np.log([1., 10., 6., 3.]), (2, 19, 4))
        for norm in (True, False):
            z = 16 if norm else 20
            for mode, ids, weights in [
                ("nofallback", [1, 2], [0, 6/z]),
                ("renorm_survivors", [1, 2], [0, 1]),
                ("sink_topk", [2, 3], [6/z, 3/z]),
                ("sink_all_live", [0, 2, 3], [1/z, 6/z, 3/z]),
            ]:
                with self.subTest(mode=mode, norm=norm):
                    self.meta["spec"]["routed_mode"] = mode
                    b = self.block()
                    result = b.forward(self.x, logits, top_k=2, norm_topk_prob=norm)
                    selected = tuple(sorted(set(ids) - {1}))
                    self.assertEqual(result.experts_executed, selected)
                    self.assertEqual(result.macs, 38 * 3 * 64 * (64 + 32 * (len(selected)-1)))
                    np.testing.assert_array_equal(result.indices, np.broadcast_to(ids, result.indices.shape))
                    np.testing.assert_allclose(result.scores, np.broadcast_to(weights, result.scores.shape),
                                               atol=1e-7)
                    y = sum(w * dense_output(self.x, self.oracle[e]) for e, w in zip(ids, weights) if w)
                    np.testing.assert_allclose(result.output, y, atol=3e-6, rtol=3e-6)

    def test_mixed_batch_dead_only_tie_and_cost(self):
        logits = np.array([[0., 0, 0, 0], [1., 5000, 0, 1], [1., 2, 4, 0], [4., 1, 1, 1]])
        x = self.x[0, :4]
        block = self.block()
        kwargs = dict(top_k=1, norm_topk_prob=True)
        result = block.forward(x, logits, **kwargs)
        self.assertEqual(result.macs, 3 * 64 * (32 + 64 + 32))
        self.assertEqual(result.experts_executed, (0, 2))
        np.testing.assert_array_equal(result.indices[:, 0], [0, 1, 2, 0])
        np.testing.assert_array_equal(result.output[1], 0.)
        singles = [block.forward(a, b, **kwargs) for a, b in zip(x, logits)]
        self.assertEqual(singles[1].experts_executed, ())
        self.assertEqual(singles[1].macs, 0)
        np.testing.assert_allclose(result.output, [s.output for s in singles], atol=2e-6)

    def test_all_live_renorm_does_not_override_norm_false(self):
        self.meta["spec"]["routed_mode"] = "renorm_survivors"
        for field in ("live_r_mask", "bias", "b0.remap", "b1.remap"):
            key = "L03." + field
            self.t[key] = self.t[key][[0, 2, 3]]
        result = self.block().forward(self.x[0, 0], np.zeros(3), top_k=2, norm_topk_prob=False)
        np.testing.assert_allclose(result.scores, [1/3, 1/3])

    def test_shared_delta_is_separate_and_unfused(self):
        rng = np.random.default_rng(1)
        gate, up, down, delta = rng.normal(size=(4, 7, 64)) * .1
        selector = rng.normal(size=(1, 64)) * .1
        x = self.x[0]
        base = self.block()
        self.t["L03.dW_sh"] = delta
        adjusted = self.block()
        self.assertTrue(adjusted.has_shared_delta)
        self.assertFalse(base.has_shared_delta)
        np.testing.assert_array_equal(base.expert(x, 0), adjusted.expert(x, 0))
        g = x @ gate.T
        expected = ((g / (1 + np.exp(-g)) * (x @ up.T)) @ (down + delta)) / (1 + np.exp(-x @ selector.T))
        actual = adjusted.shared(x, gate=gate, up=up, down=down.T, selector=selector)
        np.testing.assert_allclose(actual, expected, atol=2e-6)

    def test_reject_broken_layer_before_first_route(self):
        for key, transform in [
            ("live_r_mask", lambda a: [1, 2, 1, 1]),
            ("live_r_mask", lambda a: [1, 1, 1, 1]),
            ("b0.remap", lambda a: [1, 2, 2, 1]),
            ("b0.remap", lambda a: [1, 2, 2, -1]),
            ("b1.remap", lambda a: [0, 1, 1, 1]),
            ("b1.active", lambda a: ~a),
            ("b0.gu.weight", lambda a: a.astype(np.int32)),
            ("b1.dn.weight", lambda a: a[..., :-1]),
            ("b0.dn.scales", lambda a: a * np.nan),
            ("b1.gu.biases", lambda a: a[:, :-1]),
            ("bias", lambda a: a.T),
            ("dW_sh", lambda a: np.zeros((64, 7))),
        ]:
            with self.subTest(key=key):
                name = "L03." + key
                broken = {**self.t, name: transform(self.t.get(name))}
                with self.assertRaises(ValueError):
                    PackedMoE(broken, self.meta, 3, 64)
        del self.t["L03.b1.gu.weight"]
        with self.assertRaisesRegex(ValueError, "missing tensor"):
            self.block()

    def test_reject_unknown_format_and_bad_calls(self):
        block = self.block()
        for fmt in [dict(bits=6), dict(group_size=16), dict(mode="mxfp4")]:
            old = self.meta["layers"]["L03"]["dn_fmt"]
            self.meta["layers"]["L03"]["dn_fmt"] = {**old, **fmt}
            with self.assertRaises(ValueError):
                self.block()
            self.meta["layers"]["L03"]["dn_fmt"] = old
        for eid in (1, -1, 4, True, 0.0):
            with self.assertRaises(ValueError):
                block.expert(self.x, eid)
        for logits, k in [(np.ones(4), 1), (np.ones((2, 19, 4)), 5),
                          (np.full((2, 19, 4), np.inf), 1), (np.ones((2, 19, 4)), True)]:
            with self.assertRaises(ValueError):
                block.forward(self.x, logits, top_k=k, norm_topk_prob=False)
        for x in (self.x * np.nan, self.x[..., 1:], self.x[:0], self.x.astype(int)):
            with self.assertRaises(ValueError):
                block.expert(x, 0)

    def test_r2_dimensions_with_analytic_weights_and_no_output_bias(self):
        # Real interface sizes, controlled weights. All 256 experts have four
        # active channels in a G64 bucket. No donor data or foreign runtime.
        n, d, width = 256, 2048, 64
        fmt = dict(bits=4, group_size=64, mode="affine")
        meta = dict(format="cale_standalone_mlx_v1", moe_bits=4,
                    spec=dict(routed_mode="nofallback", top_k_live=8),
                    layers={"L39": dict(n_buckets=1, gu_fmt=fmt, dn_fmt=fmt)})
        active = np.zeros((n + 1, width), bool)
        active[:n, :4] = True
        t = {"L39.live_r_mask": np.ones(n, np.uint8),
             "L39.b0.remap": np.arange(n, dtype=np.uint32),
             "L39.b0.active": active}
        for field, rows, cols in (("gu", 2*width, d), ("dn", d, width)):
            key = "L39.b0." + field
            words = np.full((1, rows, 1), 0x33333333, np.uint32)
            if field == "gu":
                words[:, :width] = 0x11111111
                words[:, width:] = 0x22222222
            t[key + ".weight"] = np.broadcast_to(words, (n + 1, rows, cols // 8))
            shape = (n + 1, rows, cols // 64)
            t[key + ".scales"] = np.broadcast_to(np.float32(1), shape)
            t[key + ".biases"] = np.broadcast_to(np.float32(0), shape)
        block = PackedMoE(t, meta, 39, d)
        x = np.zeros(d, np.float32)
        x[-1] = 1
        result = block.forward(x, np.arange(n, dtype=np.float32), top_k=8, norm_topk_prob=True)
        self.assertEqual(result.output.dtype, np.float32)
        self.assertEqual(result.experts_executed, tuple(range(248, 256)))
        self.assertEqual(result.macs, 3_145_728)
        np.testing.assert_allclose(result.output, 4*2*3/(1+np.exp(-1)), rtol=3e-6)

    def test_sink_topk_can_exceed_teacher_mass_and_clamps_to_live_count(self):
        self.meta["spec"].update(routed_mode="sink_topk", top_k_live=100)
        result = self.block().forward(self.x[0, 0], np.log([3., 1., 5., 2.]),
                                      top_k=1, norm_topk_prob=True)
        np.testing.assert_array_equal(result.indices, [2, 0, 3])
        np.testing.assert_allclose(result.scores, [1., 0.6, 0.4], rtol=2e-6)

    def test_missing_or_ambiguous_format_is_not_guessed(self):
        for invalid in [{"moe_bits": 6}, {"layers": {}}, {"format": "hyperlab_packed_v1"},
                        {"spec": {"routed_mode": "foo"}}, {"spec": {"top_k_live": 0}}]:
            with self.assertRaises(ValueError):
                PackedMoE(self.t, {**self.meta, **invalid}, 3, 64)

    def test_vanishing_survivor_has_no_work(self):
        self.meta["spec"].update(routed_mode="renorm_survivors")
        result = self.block().forward(self.x[0, 0], np.array([-80., 0., -30., -40.]),
                                      top_k=2, norm_topk_prob=True)
        np.testing.assert_array_equal(result.scores, [0., 0.])
        self.assertEqual(result.macs, 0)

    def test_detached_kernel_keeps_no_donor_storage(self):
        import gc
        import weakref

        block = self.block()
        donor = weakref.ref(block)
        kernel = block.detach(0)
        self.assertEqual((kernel.layer, kernel.expert_id, kernel.hidden_size), (3, 0, 64))
        self.assertEqual(kernel.macs, 3 * 32 * 64)
        # W4 words + two FP32 parameters per group + active mask + output bias.
        self.assertEqual(kernel.packed_bytes, 6144//2 + 6144//32*8 + 32 + 64*4)
        del block
        self.t.clear()
        gc.collect()
        self.assertIsNone(donor())
        np.testing.assert_allclose(kernel(self.x), dense_output(self.x, self.oracle[0]), atol=3e-6)

    def test_explicit_digest_and_fail_closed_capsule_format(self):
        from hashlib import sha256
        from vibeweights.moe11co import restore

        kernel = self.block().detach(3)
        blob = kernel.pack()
        self.assertEqual(len(blob), kernel.packed_bytes + 36)
        digest = sha256(blob).hexdigest()
        recovered = restore(blob, digest)
        self.assertEqual(blob, recovered.pack())
        np.testing.assert_array_equal(recovered(self.x), kernel(self.x))
        with self.assertRaisesRegex(ValueError, "digest"):
            restore(blob, "0" * 64)
        # Recompute the digest for malformed capsules to hit the parser itself.
        for bad in [blob[:10], blob[:-1], blob + b"\0", b"X" + blob[1:],
                    blob[:24] + bytes(4) + blob[28:], blob[:36] + bytes(32) + blob[68:],
                    blob[:36] + b"\x02" + blob[37:], blob[:-4] + bytes.fromhex("0000c07f")]:
            with self.assertRaises(ValueError):
                restore(bad, sha256(bad).hexdigest())

    def test_capsule_restart_without_bias_or_tensor_files(self):
        from hashlib import sha256
        from pathlib import Path
        import subprocess
        import sys
        import tempfile

        del self.t["L03.bias"]
        kernel = self.block().detach(2)
        blob = kernel.pack()
        digest = sha256(blob).hexdigest()
        code = """
import sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from vibeweights.moe11co import restore
e = restore(sys.stdin.buffer.read(), sys.argv[2])
sys.stdout.buffer.write(e(np.ones(e.hidden_size, np.float32)).tobytes())
"""
        with tempfile.TemporaryDirectory() as work:
            result = subprocess.run([sys.executable, "-I", "-c", code,
                                     str(Path(__file__).resolve().parents[1] / "src"), digest],
                                    cwd=work, input=blob, capture_output=True, timeout=30, check=True)
        np.testing.assert_allclose(np.frombuffer(result.stdout, np.float32),
                                   kernel(np.ones(64)), atol=3e-6)
