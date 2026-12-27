"""Small detached tables and an independent scalar oracle for R2's PLE prefix."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import math
from pathlib import Path
import struct
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

import depth11cy as depth


CFG = dict(vocab_size=248320, eos_token_id=248044, ngram_size=3, heads_per_ngram=8,
           ngram_vocab_size_base=10_000_000, make_ngram_vocab_size_divisible_by=512,
           split_ngram_parts=128, ple_layer_ids=[2], hc_count=2, hidden_size=1,
           ple_embed_dim=2048, ple_conv_kernel_size=2, rms_norm_eps=.25)
# First 16 primes above 10**7, enumerated independently with SymPy.
PRIMES = [10000019, 10000079, 10000103, 10000121, 10000139, 10000141, 10000169, 10000189,
          10000223, 10000229, 10000247, 10000253, 10000261, 10000271, 10000303, 10000339]
FACTORS = [23703573157769, 20109073645365, 8052911324071]


def addresses(ids):
    prefix = [248044, 248044] + ids
    for i, current in enumerate(ids):
        a = current*FACTORS[0] ^ prefix[i+1]*FACTORS[1]
        b = a ^ prefix[i]*FACTORS[2]
        for j, prime in enumerate(PRIMES):
            absolute = sum(PRIMES[:j]) + (a if j < 8 else b) % prime
            yield divmod(absolute, 1250028)


def parameters():
    arrays = dict(key_proj=np.zeros((2, 2048)), value_proj=np.zeros((1, 2048)),
                  norm_key=[0, 0], norm_query=[0, 0], norm_conv=[0, 0],
                  conv1d=[[[2], [0]], [[-1], [0]]])
    arrays["key_proj"][:, 0] = [1, -1]
    arrays["value_proj"][0, -1] = 1
    w = {"ple." + k + ".weight": np.array(v, np.float32) for k, v in arrays.items()}
    for key, values in (("layer_multipliers", FACTORS), ("ngram_heads_vocab_sizes", PRIMES),
                        ("ngram_heads_offsets", [sum(PRIMES[:j]) for j in range(16)])):
        w["ple.ple_embedding." + key] = np.array(values, np.int64)
    return w


class Prefix(unittest.TestCase):
    def test_bad_lengths_and_nonfinite_errors(self):
        x = np.zeros((2, 2, 1), np.float32)
        for ids in ([65], [65, 66, 67]):
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                depth.reference_ple(x, ids, parameters(), CFG, lambda *_: np.zeros(128))
        for candidate, reference in ((np.nan, 0.), (np.inf, 1.), (1., np.nan)):
            with self.subTest(candidate=candidate, reference=reference), self.assertRaises(ArithmeticError):
                depth.first.relative(np.array([candidate]), np.array([reference]))

    def test_planner_union_and_budget(self):
        token_ids = {"A": [90, 100], "B": [100, 90], "C": [90, 100]}
        front = SimpleNamespace(cfg=CFG, weights=[{}, parameters()], tokenize=token_ids.__getitem__)
        want = set()
        for seq in ([65, 66], [65, 66, 67, 65, 66, 67], *token_ids.values()):
            want.update(addresses(seq))
        examples = [("train", "A", 0), ("theme", "B", 2), ("wording", "C", 3)]
        with patch.object(depth.cz, "cases", return_value=examples):
            with patch.object(depth.store, "MAX_ROWS", len(want)):
                self.assertEqual(depth.plan(front), want)
            with patch.object(depth.store, "MAX_ROWS", len(want) - 1):
                with self.assertRaises(ValueError):
                    depth.plan(front)

    def test_delayed_tap_gates_and_exact_address_order(self):
        ids = [65, 66, 67, 65]
        x = np.array([[1, 2], [-3, .25], [0, -1], [1, -2]], np.float32)[:, :, None]
        w = parameters()
        ordered = list(addresses(ids))
        seen = []

        def fetch(shard, row):
            seen.append((shard, row))
            vector = np.zeros(128, np.float32)
            vector[0], vector[-1] = (row % 13 + 1)/4, (row % 7 + 1)/2
            return vector

        def norm(y):
            return y/math.sqrt(y*y + .25)

        expected = x.astype(float)
        for j, tap in enumerate((2, -1)):
            for i in range(4):
                key = (ordered[16*i][1] % 13 + 1)/4 * (1 if j == 0 else -1)
                strength = (ordered[16*i+15][1] % 7 + 1)/2
                dot = norm(key) * norm(float(x[i, j, 0]))
                logit = math.copysign(math.sqrt(max(abs(dot), 1e-6)), dot) if dot else 0
                branch = strength / (1 + math.exp(-logit))
                expected[i, j, 0] += branch
                if i == 0:
                    delay = tap * norm(branch)
                    expected[3, j, 0] += delay / (1 + math.exp(-delay))
        result = depth.reference_ple(x, ids, w, CFG, fetch)
        self.assertEqual(seen, ordered)
        np.testing.assert_allclose(result, expected, atol=1e-12, rtol=1e-12)
        np.testing.assert_allclose(depth.pe.ple(x, ids, w, CFG, fetch), expected, atol=2e-6)
        w["ple.conv1d.weight"].fill(0)
        local = depth.reference_ple(x, ids, w, CFG, fetch)
        np.testing.assert_array_equal(result[:3], local[:3])
        self.assertGreater(result[3, 0, 0] - local[3, 0, 0], .1)
        self.assertLess(result[3, 1, 0] - local[3, 1, 0], -.1)
        with self.assertRaises(ValueError):
            depth.reference_ple(x, [65, 248044, 67, 65], w, CFG, fetch)


class Snapshot(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)/"rows.vw"
        self.files = [Path(temp.name)/name for name in depth.store.SHARDS]
        for i, f in enumerate(self.files):
            f.write_bytes(bytes(i+1))
        self.rows = {(127, 1250027): np.arange(128, dtype=np.float32),
                     (0, 0): np.linspace(-1, 1, 128, dtype=np.float32)}
        self.keys = set(self.rows)
        self.parts = [{(0, 0): self.rows[0, 0]}, {}, {(127, 1250027): self.rows[127, 1250027]}]

    def save(self, files=None, parts=None):
        with patch.object(depth.store, "read_shard", side_effect=parts or self.parts), redirect_stdout(StringIO()):
            return depth.save_rows(self.path, self.keys, files or self.files)

    def test_exact_binary_and_no_fallback(self):
        meta = self.save()
        raw = b"".join(struct.pack("<II128f", *k, *self.rows[k]) for k in sorted(self.keys))
        self.assertEqual(self.path.read_bytes(), raw)
        self.assertEqual(meta, dict(sha256=sha256(raw).hexdigest(), bytes=1040, rows=2,
                                    verified=6, payload_read=160))
        with self.assertRaises(FileExistsError):
            self.save()
        lookup = depth.load_rows(self.path, meta, self.keys)
        self.path.unlink()
        for key in self.keys:
            np.testing.assert_array_equal(lookup(*key), self.rows[key])
        with self.assertRaises(ValueError):
            lookup(0, 1)

    def test_incomplete_or_overlapping_shards(self):
        a, b, c = self.files
        first, empty, last = self.parts
        for files, parts in (([a, c], [first, last]), ([a, b, a], self.parts),
                             (self.files, [first, first, last]), (self.files, [first, empty, empty]),
                             (self.files, [first, {(1, 1): self.rows[0, 0]}, last])):
            with self.assertRaises(ValueError):
                self.save(files, parts)
            self.assertFalse(self.path.exists())

    def test_fail_closed_before_creating_invalid_table(self):
        row = np.zeros(128, np.float32)
        cases = [{}, {(128, 0): row}, {(0, 1250028): row}, {(True, 1): row}]
        for bad in (row[:1], row[None], row.astype(float), np.full(128, np.inf, np.float32)):
            cases.append({(0, 0): bad})
        for i, batch in enumerate(cases):
            self.keys = set(batch)
            self.path = self.path.with_name(f"bad{i}")
            with self.subTest(i=i):
                with self.assertRaises(ValueError):
                    self.save(parts=[batch, {}, {}])
                self.assertFalse(self.path.exists())

    def test_corruption_even_with_recomputed_hash(self):
        meta = self.save()
        raw = self.path.read_bytes()
        for bad in (dict(meta, rows=3), dict(meta, bytes=7), dict(meta, sha256="0"*64)):
            with self.assertRaises(ValueError):
                depth.load_rows(self.path, bad, self.keys)
        with patch.object(depth.store, "MAX_ROWS", 1), self.assertRaises(ValueError):
            depth.load_rows(self.path, meta, self.keys)
        for damaged in (raw[:-1], raw + b"!", raw[:520]*2,
                        struct.pack("<II", 45, 99) + raw[8:],
                        raw[:8] + struct.pack("<f", float("nan")) + raw[12:]):
            self.path.write_bytes(damaged)
            updated = dict(meta, sha256=sha256(damaged).hexdigest(), bytes=len(damaged))
            with self.assertRaises(ValueError):
                depth.load_rows(self.path, updated, self.keys)


if __name__ == "__main__":
    unittest.main()
