"""Small pinned donor. Actual vocabulary, export, package IO, context and mixer."""
import base64
from hashlib import sha256
import json
from pathlib import Path
import string
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

from vibeweights import front11cy as front
from vibeweights import native11cr as cr
from vibeweights.tensor11cn import SafeTensorSet


def write(path, entries):
    header = {}
    raw = bytearray()
    for name, (kind, data) in entries.items():
        start = len(raw)
        raw.extend(data.tobytes())
        header[name] = dict(dtype=kind, shape=data.shape, data_offsets=[start, len(raw)])
    head = json.dumps(header).encode()
    path.write_bytes(len(head).to_bytes(8, "little") + head + raw)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def layer(i):
    return SimpleNamespace(layer=i, declared_norm=True, branch=SimpleNamespace(mode="nofallback"),
                           forward=lambda x, *, norm_topk_prob: (np.ones_like(x), i))


def stand_in(root, i, path):
    path.write_bytes(bytes([i]))
    return layer(i), digest(path), {}


def donor(root):
    # Missing punctuation in the retained rows must not renumber later ranks.
    tokens = [b".", b" "] + [c.encode() for c in string.ascii_letters]
    tokens += [b"bc", b"ab", b"!", b" a", b"aaa", b"aa", b"a b", b"abc"]
    (root/cr.TOKENIZER).write_bytes(b"".join(base64.b64encode(t) + b" %d\n" % i
                                             for i, t in enumerate(tokens)))
    cfg = dict(front.SPEC, layer_types=["linear_attention"] * 3)
    q = {cr.EMBED: dict(mode="affine", bits=8, group_size=64)}
    (root/cr.CONFIG).write_text(json.dumps(dict(text_config=cfg, quantization=q)))
    n = len(tokens)
    weights = np.repeat(np.arange(n, dtype="<u4")[:, None] * 0x01010101, 512, axis=1)
    entries = {cr.EMBED + ".weight": ("U32", weights),
               cr.EMBED + ".scales": ("BF16", np.full((n, 32), 0x3f00, "<u2")),
               cr.EMBED + ".biases": ("BF16", np.full((n, 32), 0xbf80, "<u2"))}
    for key, shape in front.shapes(cfg).items():
        entries[front.prefix(0) + key] = ("F32", np.zeros(shape, "<f4"))
        if key.startswith("attn_hyper_connection.") and "block_inject" not in key:
            entries[front.MIXER + key.split(".", 1)[1]] = ("F32", np.zeros(shape, "<f4"))
    for decoy in ("0.mlp.gate.weight", "1.unused", "10.unused"):
        entries[front.BASE + "layers." + decoy] = ("F32", np.zeros(2, "<f4"))
    write(root/cr.BACKBONE, entries)
    return tokens


class FrontTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)/"source"
        self.root.mkdir()
        self.out = self.root.parent/"front"
        # Keep embedding width, shrink projections. Large routed experts are isolated.
        small = patch.dict(front.SPEC, hc_count=2, hc_lowrank=2, linear_num_key_heads=1,
                           linear_num_value_heads=1, linear_key_head_dim=4, linear_value_head_dim=4)
        small.start()
        self.addCleanup(small.stop)
        self.tokens = donor(self.root)
        pins = patch.dict(cr.DIGESTS, {p.name: digest(p) for p in self.root.iterdir()})
        pins.start()
        self.addCleanup(pins.stop)

    def send(self):
        with patch.object(cr, "export_layer", stand_in):
            return front.export(self.root, self.out)

    def test_roundtrip_sparse_ranks_and_word_boundaries(self):
        record = self.send()
        with SafeTensorSet([self.out/"front.safetensors"]) as package:
            self.assertFalse(any("unused" in k or ".mlp." in k for k in package))
        with patch.object(cr.Layer, "load", return_value=layer(0)) as load:
            model = front.Front(self.out, record)
            load.assert_called_once_with(self.out/"mlp0.safetensors", record["mlps"][0]["pin"])
        self.assertEqual(len(self.tokens) - 3, record["tokens"])
        with cr.donor_files([self.root/cr.BACKBONE]) as source:
            lex = cr.Lexicon(self.root/cr.TOKENIZER, source)
            for text in ("abc", " abc", "a b", "aaa", "Ab a b", "bc aa ab"):
                self.assertEqual(model.tokenize(text), lex.ids(text))
        for text, parts in (("abc", [b"abc"]), (" abc", [b" a", b"bc"]),
                            ("a b", [b"a", b" ", b"b"]), ("ab", [b"ab"])):
            self.assertEqual(model.tokenize(text), [self.tokens.index(t) for t in parts])
        ids = model.tokenize("abc abc")
        ids.append(ids[0])
        x = model.start(ids)
        want = np.array(ids) * .5 - 1
        np.testing.assert_array_equal(x, np.broadcast_to(want[:, None, None], (len(ids), 2, 2048)))
        pre, y, trace = model.block(x[None])
        self.assertEqual(trace, 0)
        np.testing.assert_array_equal(y, x[None] + 1)
        np.testing.assert_allclose(model.read(y), .5, atol=1e-5)
        for bad in ([], [0], [True], [-1], [1.0], [len(self.tokens)]):
            with self.assertRaises(ValueError):
                model.embeddings(bad)
        for bad in ("", "b!", "a  b", "a "):
            with self.assertRaises(ValueError):
                model.tokenize(bad)
        for args in (dict(idx=True), dict(idx=1), dict(augmented=True)):
            with self.assertRaises(ValueError):
                model.block(x[None], **args)
        with self.assertRaises(ValueError):
            front.inject(pre, np.full((len(ids), 2048), np.nan))

    def test_collisions_preserve_source_and_existing_package(self):
        with self.assertRaises(ValueError):
            front.export(self.root, self.root/"nested")
        self.assertFalse((self.root/"nested").exists())
        self.out.mkdir()
        existing = self.out/"front.safetensors"
        existing.write_bytes(b"preserve")
        with self.assertRaises(FileExistsError):
            front.export(self.root, self.out)
        self.assertEqual(existing.read_bytes(), b"preserve")
        for p in self.root.iterdir():
            self.assertEqual(digest(p), cr.DIGESTS[p.name])

    def test_source_pins(self):
        (self.root/cr.TOKENIZER).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "digest"):
            self.send()
        self.assertFalse((self.out/"front.safetensors").exists())

    def test_package_origin_and_slot(self):
        record = self.send()
        normalization, route = layer(0), layer(0)
        normalization.declared_norm = False
        route.branch.mode = "fallback"
        for bad_layer in (layer(1), normalization, route):
            with patch.object(cr.Layer, "load", return_value=bad_layer):
                with self.assertRaisesRegex(ValueError, "slot"):
                    front.Front(self.out, record)
        with patch.object(cr, "R2", "unexpected"), self.assertRaises(ValueError):
            front.Front(self.out, record)
        for bad in (dict(record, depth=2), dict(record, mlps=[]), dict(record, front="0"*64)):
            with self.assertRaises(ValueError):
                front.Front(self.out, bad)

    def test_bad_descriptor_and_ranks(self):
        record = self.send()
        package = self.out/"front.safetensors"
        with SafeTensorSet([package]) as source:
            data = source[cr.INFO]
        write(package, {cr.INFO: ("U8", data[None, :])})
        with self.assertRaisesRegex(ValueError, "descriptor"):
            front.Front(self.out, dict(record, front=digest(package)))
        for pair in ((1, "a"), (2, " "), (2, "."), (False, "a")):
            info = json.loads(data.tobytes())
            info["words"][1] = pair
            write(package, {cr.INFO: ("U8", np.frombuffer(json.dumps(info).encode(), "u1"))})
            with self.subTest(pair=pair), self.assertRaisesRegex(ValueError, "inventory"):
                front.Front(self.out, dict(record, front=digest(package)))

    def test_bad_mixer_before_loading_experts(self):
        record = self.send()
        package = self.out/"front.safetensors"
        with SafeTensorSet([package]) as source:
            tensors = {k: (source.dtype(k), source[k]) for k in source}
        for name, (kind, a) in list(tensors.items()):
            if kind == "BF16":
                tensors[name] = (kind, (a.view("<u4") >> 16).astype("<u2"))
        with patch.object(cr.Layer, "load") as load:
            for name in ("hc_norm.weight", "input_mix_weight_down.weight", "input_mix_weight_up.weight"):
                key = front.MIXER + name
                for missing in (True, False):
                    broken = tensors.copy()
                    kind, values = broken.pop(key)
                    if not missing:
                        broken[key] = (kind, values[:-1])
                    write(package, broken)
                    with self.subTest(name=name, missing=missing), self.assertRaisesRegex(ValueError, "mixer"):
                        front.Front(self.out, dict(record, front=digest(package)))
            load.assert_not_called()


class SubsetTest(unittest.TestCase):
    def test_quant_audit_keeps_layers_separate(self):
        name = front.prefix(0) + "in_proj"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"source"
            write(path, {name + ".weight": ("U32", np.full((1, 16), 0x01020304, "<u4")),
                         name + ".scales": ("BF16", np.full((1, 1), 0x3f00, "<u2")),
                         name + ".biases": ("BF16", np.full((1, 1), 0xbf80, "<u2")),
                         front.prefix(1) + "decoy": ("F32", np.array([np.nan], "<f4"))})
            seen = []
            with SafeTensorSet([path]) as source:
                quant = {name: dict(mode="affine", bits=8, group_size=64)}
                result = front.decode(source, front.prefix(0), quant, lambda *args: seen.append(args))
                with self.assertRaises(ValueError):
                    front.decode(source, front.prefix(0), {})
            self.assertEqual(len(seen), 1)
            self.assertEqual((seen[0][0], seen[0][4]), (name + ".weight", 8))
            self.assertEqual(set(result), {"in_proj.weight"})
            value = result["in_proj.weight"]
            self.assertFalse(value.flags.writeable)
            np.testing.assert_array_equal(value, np.tile([[1., .5, 0., -.5]], (1, 16)))

    def test_bounded_gather(self):
        key = cr.EMBED + ".weight"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"table"
            data = np.arange(8193, dtype="<u4")[:, None]
            scale = cr.EMBED + ".scales"
            write(path, {key: ("U32", data), scale: ("F16", np.ones((3, 1), "<f2"))})
            with SafeTensorSet([path], max_bytes=2048 * 4) as table:
                ids = [0, 2047, 2048, 8192]
                subset = front._Subset(table, ids)
                np.testing.assert_array_equal(subset[key], data[ids])
                self.assertLessEqual(table.bytes_read, (4096 + 1)*4)
                with self.assertRaises(ValueError):
                    front._Subset(table, [0])[scale]
                for bad in ([], [-1, 0], [0, 8193], [2, 1], [1, 1], [True]):
                    with self.subTest(ids=bad), self.assertRaises(ValueError):
                        front._Subset(table, bad)[key]


if __name__ == "__main__":
    unittest.main()
