"""Offline R2 fixtures with test-only source pins and one injected write failure."""
import base64
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from vibeweights import native11cr as cr
from vibeweights.tensor11cn import SafeTensorSet


STEM = "language_model.model.layers.7.mlp."
SH = STEM + "shared_expert."
SELECTOR = STEM + "shared_expert_gate"
EMBED = "language_model.model.embed_tokens"


def write_fixture(path, entries):
    # Independent minimal writer, deliberately no use of cr._write or DTYPES.
    header, data = {"__metadata__": None}, bytearray()
    for name, (kind, a) in entries.items():
        first = len(data)
        data.extend(a.tobytes())
        header[name] = dict(dtype=kind, shape=a.shape, data_offsets=[first, len(data)])
    head = json.dumps(header).encode()
    path.write_bytes(len(head).to_bytes(8, "little") + head + data)


def raw_entries(path):
    data = path.read_bytes()
    end = int.from_bytes(data[:8], "little") + 8
    header = json.loads(data[8:end])
    entries = {}
    for key, desc in header.items():
        if key == "__metadata__":
            continue
        a, b = desc["data_offsets"]
        entries[key] = (desc["dtype"], desc["shape"], data[end+a:end+b])
    return entries


def w8(data, name, rows, columns, code, group=64):
    data[name+".weight"] = ("U32", np.full((rows, columns//4), code, "<u4"))
    data[name+".scales"] = ("F16", np.full((rows, columns//group), .5, "<f2"))
    data[name+".biases"] = ("F16", np.full((rows, columns//group), -1, "<f2"))


def create_donor(root):
    # BF16 +2, +1 and -0 bit patterns. Only original IDs 9 and 23 have live channels.
    gate = np.zeros((256, 2048), "<u2")
    gate[9, 0], gate[23, 0], gate[31, 10] = 0x4000, 0x3f80, 0x8000
    data = {STEM+"gate.weight": ("BF16", gate),
            "language_model.model.layers.17.mlp.gate.weight": ("U8", np.zeros(2, "u1"))}
    quant = {}
    for name, rows, cols, byte, group in [
        (SH+"gate_proj", 512, 2048, 4, 64),
        (SH+"up_proj", 512, 2048, 6, 64),
        (SH+"down_proj", 2048, 512, 2, 128),
        (SELECTOR, 1, 2048, 2, 64),
    ]:
        w8(data, name, rows, cols, byte*0x01010101, group)
        quant[name] = dict(bits=8, group_size=group, mode="affine")
    # Only the first shared hidden channel contributes. Selector is exactly 0.
    data[SH+"down_proj.weight"][1][:, 0] = 0x02020204
    w8(data, EMBED, 10, 2048, 0x04030201)
    data[EMBED+".biases"][1][:] = np.arange(10)[:, None]
    write_fixture(root/cr.BACKBONE, data)
    remap = np.full(256, 2, "<u4")
    remap[9], remap[23] = 1, 0
    active = np.zeros((3, 64), bool)
    active[:2, 0] = True
    bucket = {"L07.live_r_mask": ("U8", (remap < 2).astype("u1")),
              "L07.b0.active": ("BOOL", active), "L07.b0.remap": ("U32", remap)}
    for side, rows, cols in (("gu", 128, 2048), ("dn", 2048, 64)):
        k = "L07.b0." + side
        bucket[k+".weight"] = ("U32", np.full((3, rows, cols//8), 0x11111111, "<u4"))
        bucket[k+".scales"] = ("BF16", np.full((3, rows, cols//64), 0x3f80, "<u2"))
        bucket[k+".biases"] = ("BF16", np.zeros((3, rows, cols//64), "<u2"))
    bucket["L07.b0.gu.weight"][1][:, 64:] = 0x22222222
    bucket["L07.b0.dn.weight"][1][1] = 0x33333333
    write_fixture(root/cr.SECOND, bucket)
    # Decoy is a valid unrelated shard. Its bytes must not enter the transfer.
    write_fixture(root/cr.FIRST, {"L00.live_r_mask": ("U8", np.ones(256, "u1"))})
    fmt = dict(bits=4, group_size=64, mode="affine")
    meta = dict(format="cale_standalone_mlx_v1", moe_bits=4, moe_shards=[cr.FIRST, cr.SECOND],
                spec=dict(routed_mode="nofallback", top_k_live=8),
                layers={"L07": dict(n_buckets=1, gu_fmt=fmt, dn_fmt=fmt)})
    config = dict(text_config=dict(hidden_size=2048, num_experts_per_tok=8, num_experts=256,
                                   norm_topk_prob=True), quantization=quant)
    (root/cr.META).write_text(json.dumps(meta))
    (root/cr.CONFIG).write_text(json.dumps(config))
    tokens = [b"a", b"b", b"c", b" ", b"bc", b"ab", b" a", b"aa", b"aaa", b"abc"]
    (root/cr.TOKENIZER).write_bytes(b"".join(base64.b64encode(t)+b" "+str(i).encode()+b"\n"
                                             for i, t in enumerate(tokens)))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


class NativeLayer(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.out = self.root / "recipient.safetensors"
        create_donor(self.root)
        pins = patch.dict(cr.DIGESTS, {p.name: digest(p) for p in self.root.iterdir()})
        pins.start()
        self.addCleanup(pins.stop)

    def test_roundtrip_exact_tensor_bits_and_independent_oracle(self):
        b, pin, stats = cr.export_layer(self.root, 7, self.out)
        self.assertEqual(pin, digest(self.out))
        self.assertEqual(stats["files"], [cr.BACKBONE, cr.SECOND])
        self.assertEqual(stats["verified"], sum((self.root/n).stat().st_size for n in stats["files"]))
        sent = raw_entries(self.out)
        sent.pop("vw.layer.spec")
        original = {k: v for n in stats["files"] for k, v in raw_entries(self.root/n).items()
                    if k.startswith((STEM, "L07."))}
        self.assertEqual(sent.keys(), original.keys())
        for key in original:
            self.assertTrue(sent[key] == original[key], key)
        for p in self.root.iterdir():
            if p != self.out:
                p.unlink()
        local = cr.Layer.load(self.out, pin)
        self.out.unlink()
        x = np.zeros((2, 2048), np.float32)
        x[0, 0] = 1
        for norm in (True, False):
            y, r = local.forward(x, norm_topk_prob=norm)
            before, rb = b.forward(x, norm_topk_prob=norm)
            np.testing.assert_array_equal(y, before)
            np.testing.assert_array_equal(r.indices, rb.indices)
            np.testing.assert_array_equal(r.scores, rb.scores)
            np.testing.assert_array_equal(r.indices[0, :2], [9, 23])
            self.assertEqual(r.experts_executed, (9, 23))
            sig = 1 / (1 + np.exp(-1))
            den = np.exp(2) + np.exp(1) + (6 if norm else 254)
            expected = sig * (6*np.exp(2) + 2*np.exp(1)) / den
            np.testing.assert_allclose(r.output[0], expected, rtol=3e-6)
            np.testing.assert_allclose(y[0], sig + expected, rtol=3e-6)
            np.testing.assert_array_equal(y[1], 0.)

    def test_missing_recipe_fields_rejected_at_load(self):
        cr.export_layer(self.root, 7, self.out)
        raw = raw_entries(self.out)
        info = json.loads(raw["vw.layer.spec"][2])
        for path in [("schema",), ("meta",), ("norm",), ("quant", SELECTOR),
                     ("quant", SH+"gate_proj", "bits"), ("meta", "layers")]:
            with self.subTest(path=path):
                recipe = json.loads(json.dumps(info))
                obj = recipe
                for field in path[:-1]:
                    obj = obj[field]
                del obj[path[-1]]
                with SafeTensorSet([self.out]) as f, self.assertRaises(ValueError):
                    cr.Layer(f, recipe)

    def test_bad_shared_shape_rejected_at_export_before_forward(self):
        path = self.root/cr.BACKBONE
        with SafeTensorSet([path]) as f:
            entries = {k: (f.dtype(k), f[k]) for k in f}
        # Preserve BF16 encoding in this revised fixture.
        entries[STEM+"gate.weight"] = ("BF16", (entries[STEM+"gate.weight"][1].view("u4") >> 16).astype("<u2"))
        w8(entries, SELECTOR, 2, 2048, 0x02020202)
        write_fixture(path, entries)
        cr.DIGESTS[path.name] = digest(path)
        with self.assertRaises(ValueError):
            cr.export_layer(self.root, 7, self.out)
        self.assertFalse(self.out.exists())

    def test_lexicon_rank_order_prefix_spaces_and_affine_row_selection(self):
        with cr.donor_files([self.root/cr.BACKBONE]) as tensors:
            lex = cr.Lexicon(self.root/cr.TOKENIZER, tensors)
            self.assertEqual(lex.ids("abc"), [9])
            self.assertEqual(lex.ids(" abc"), [6, 4])
            self.assertEqual(lex.ids("aaa a"), [8, 6])
            self.assertEqual(lex.ids("ab c"), [5, 3, 2])
            self.assertEqual(lex.ids("aaaa"), [7, 7])
            start = tensors.bytes_read
            np.testing.assert_array_equal(lex(" abc"), np.tile([5.5, 6., 6.5, 7.], 512))
            self.assertEqual(tensors.bytes_read-start, 2*(2048 + 32*4))
            for invalid in ("", "a  a", "a!", "a ", "a\tb", "a\n", "a0", "ä", "<|end|>", 1):
                with self.assertRaises(ValueError):
                    lex.ids(invalid)

    def test_source_and_recipient_drift(self):
        _, pin, _ = cr.export_layer(self.root, 7, self.out)
        for name in (cr.CONFIG, cr.META, cr.BACKBONE, cr.SECOND):
            path = self.root/name
            old = path.read_bytes()
            path.write_bytes(old[:-1] + bytes([old[-1]^1]))
            target = self.root/"new.safetensors"
            with self.assertRaises(ValueError):
                cr.export_layer(self.root, 7, target)
            self.assertFalse(target.exists())
            path.write_bytes(old)
        with self.assertRaises(FileExistsError):
            cr.export_layer(self.root, 7, self.out)
        self.assertEqual(digest(self.out), pin)
        with self.out.open("ab") as dst:
            dst.write(b"!")
        with self.assertRaises(ValueError):
            cr.Layer.load(self.out, pin)

    def test_bad_shard_manifest_and_absent_second_shard(self):
        path = self.root/cr.META
        old = path.read_bytes()
        for names in [[cr.FIRST], [cr.FIRST, "../bad"], [cr.SECOND, cr.FIRST]]:
            path.write_text(json.dumps({**json.loads(old), "moe_shards": names}))
            cr.DIGESTS[path.name] = digest(path)
            with self.assertRaises(ValueError):
                cr.export_layer(self.root, 7, self.out)
        path.write_bytes(old)
        cr.DIGESTS[path.name] = digest(path)
        (self.root/cr.SECOND).unlink()
        with self.assertRaises(ValueError):
            cr.export_layer(self.root, 7, self.out)
        self.assertFalse(self.out.exists())

    def test_bad_lexicon_rank_aliases_and_digest_drift(self):
        path = self.root/cr.TOKENIZER
        old = path.read_bytes()
        path.write_bytes(old+b"ZA== 10\n")
        with self.assertRaises(ValueError):
            cr.Lexicon(path, {})
        for broken in (old+b"YQ== 10\n", old+b"ZA== 0\n", old+b"ZA== -1\n",
                       old+b"ZA== 11\n", old+b"!! 10\n"):
            path.write_bytes(broken)
            cr.DIGESTS[path.name] = digest(path)
            with self.assertRaises(ValueError):
                cr.Lexicon(path, {})

    def test_write_failure_does_not_publish_or_leave_staging_files(self):
        initial = set(self.root.iterdir())

        def fail_mid_write(path, *args):
            Path(path).write_bytes(b"partial")
            raise OSError("injected interrupt")

        with patch.object(cr, "_stream", side_effect=fail_mid_write), self.assertRaisesRegex(
                OSError, "injected interrupt"):
            cr.export_layer(self.root, 7, self.out)
        self.assertEqual(set(self.root.iterdir()), initial)
        _, pin, _ = cr.export_layer(self.root, 7, self.out)
        self.assertEqual(digest(self.out), pin)

    def test_bad_layer_number_and_forward_contract(self):
        for invalid in (-1, 40, True, 2.0, "0"):
            with self.assertRaises(ValueError):
                cr.export_layer(self.root, invalid, self.out)
        layer, _, _ = cr.export_layer(self.root, 7, self.out)
        for x in (np.zeros(2047), np.zeros((0, 2048)), np.zeros((1, 1, 2048)),
                  np.full(2048, np.inf), np.full(2048, np.nan)):
            with self.assertRaises(ValueError):
                layer.forward(x, norm_topk_prob=True)
        for bad in (None, 0, "false"):
            with self.assertRaises(ValueError):
                layer.forward(np.zeros(2048), norm_topk_prob=bad)

    def test_reject_transferred_spec_with_duplicate_keys_wrong_shape_or_wrong_type(self):
        for kind, a in [("U8", np.frombuffer(b'{"schema":"1","schema":"2"}', "u1")),
                        ("U8", np.zeros((2, 1), "u1")),
                        ("U32", np.zeros(2, "<u4"))]:
            write_fixture(self.out, {"vw.layer.spec": (kind, a)})
            error = "duplicate JSON key" if a.size > 2 else "invalid transfer spec"
            with self.assertRaisesRegex(ValueError, error):
                cr.Layer.load(self.out, digest(self.out))

    def test_affine8_unequal_groups_signed_scales_and_byte_order(self):
        # Little-endian column order is visible in all four bytes of each U32.
        data = {"p.weight": np.full((1, 32), 0xFE810200, "<u4"),
                "p.scales": np.array([[.25, -.5]], "<f2"),
                "p.biases": np.array([[-10, 4]], "<f2")}
        got = cr.affine8(data, "p", 64)
        np.testing.assert_array_equal(got[0, :64], np.tile([-10, -9.5, 22.25, 53.5], 16))
        np.testing.assert_array_equal(got[0, 64:], np.tile([4, 3, -60.5, -123], 16))
        for group in (32, 128):
            with self.assertRaises(ValueError):
                cr.affine8(data, "p", group)

    def test_missing_source_and_transfer_metadata(self):
        write_fixture(self.out, {"other": ("U8", np.zeros(2, "u1"))})
        with self.assertRaises(ValueError):
            cr.Layer.load(self.out, digest(self.out))
        self.out.unlink()
        for name, field in [(cr.CONFIG, "text_config"), (cr.META, "layers"), (cr.META, "moe_shards")]:
            path = self.root/name
            old = path.read_bytes()
            data = json.loads(old)
            del data[field]
            path.write_text(json.dumps(data))
            cr.DIGESTS[name] = digest(path)
            with self.subTest(field=field), self.assertRaises(ValueError):
                cr.export_layer(self.root, 7, self.out)
            path.write_bytes(old)
            cr.DIGESTS[name] = digest(path)
        self.assertFalse(self.out.exists())
