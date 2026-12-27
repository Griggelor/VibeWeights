"""Small physical files with all 128 logical PLE tables and four rows each."""
from hashlib import sha256
import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from vibeweights import ple_store11cy as store


def _bf16(values):
    return b''.join(struct.pack('<f', value)[2:] for value in values)


def _packet(tables, bad_type=False):
    data = bytearray()
    header = {}
    for shard in reversed(tables):
        prefix = f'language_model.model.layers.1.ple.ple_embedding.ngram_embedding.shards.{shard}.'
        for field in ('biases', 'weight', 'scales'):
            start = len(data)
            for i in range(4):
                if field == 'weight':
                    data.extend((shard + i*31 + j*17) % 256 for j in range(64))
                elif field == 'biases':
                    data.extend(_bf16([shard, -i, .5, -12.]))
                else:
                    data.extend(_bf16([.125, -.25, 2., 4.]))
            dtype = ('I32' if bad_type else 'U32') if field == 'weight' else 'BF16'
            header[prefix + field] = dict(dtype=dtype, shape=[4, 16 if field == 'weight' else 4],
                                          data_offsets=[start, len(data)])
    meta = json.dumps(header).encode()
    return struct.pack('<Q', len(meta)) + meta + data


def _scalar(shard, i):
    # Decode directly from the byte pattern with integer division, no uint32 views.
    values = []
    for j in range(64):
        byte = (shard + i*31 + j*17) % 256
        scale, bias = ((.125, shard), (-.25, -i), (2., .5), (4., -12.))[j//16]
        high, low = divmod(byte, 16)
        values.extend((low * scale + bias, high * scale + bias))
    return values


class PleStore(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.paths = [Path(tmp.name)/f'ple-{i:05d}-of-00003.safetensors' for i in (1, 2, 3)]
        self.groups = [range(43), range(43, 86), range(86, 128)]
        pins = {}
        for path, group in zip(self.paths, self.groups):
            raw = _packet(group)
            path.write_bytes(raw)
            pins[path.name] = sha256(raw).hexdigest()
        for change in (patch.object(store, '_ROWS', 4), patch.object(store, 'SHARDS', pins)):
            change.start()
            self.addCleanup(change.stop)

    def test_exact_scattered_and_consecutive_reads(self):
        rows = {(s, i) for s in (0, 42, 43, 85, 86, 127) for i in (0, 1, 3)}
        found = {}
        for path, group in zip(self.paths, self.groups):
            piece = store.read_shard(path, rows)
            self.assertEqual(set(piece), {pair for pair in rows if pair[0] in group})
            found.update(piece)
            path.unlink()
        self.assertEqual(set(found), rows)
        for key, value in found.items():
            self.assertEqual(value.dtype, np.float32)
            self.assertTrue(value.flags.owndata)
            np.testing.assert_array_equal(value, _scalar(*key))

    def test_full_digest_even_for_unrequested_table(self):
        path = self.paths[0]
        self.assertEqual(store.read_shard(path, {(43, 0)}), {})
        raw = path.read_bytes()
        path.write_bytes(raw[:-1] + bytes([raw[-1] ^ 1]))
        for rows in ({(43, 0)}, {(42, 0)}):
            with self.assertRaisesRegex(ValueError, 'digest'):
                store.read_shard(path, rows)

    def test_reject_wrong_storage_even_with_matching_hash(self):
        path = self.paths[1]
        for raw in (_packet(self.groups[1], bad_type=True), _packet(range(42, 85)),
                    _packet(range(43, 85))):
            path.write_bytes(raw)
            store.SHARDS[path.name] = sha256(raw).hexdigest()
            with self.assertRaisesRegex(ValueError, 'PLE'):
                store.read_shard(path, {(43, 0)})

    def test_bounds_checked_before_filtering_or_opening(self):
        path = self.paths[0]
        path.unlink()
        for rows in ({(127, -1)}, {(128, 0)}, {(86, 4)}, {(True, 1)}, {(1, 1.)},
                     {(1,)}, {1}, [(0, 0)]):
            with self.assertRaisesRegex(ValueError, 'PLE'):
                store.read_shard(path, rows)
        with patch.object(store, 'MAX_ROWS', 1), self.assertRaisesRegex(ValueError, 'at most'):
            store.read_shard(path, {(0, 0), (43, 0)})
        with self.assertRaisesRegex(ValueError, 'unknown PLE file'):
            store.read_shard(path.with_name('other.safetensors'), set())
