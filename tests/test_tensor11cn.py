"""Independent byte fixtures for the native data-only reader. No donor files."""
from hashlib import sha256
import json
import os
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from vibeweights.tensor11cn import DTYPES, SafeTensorSet, parse_json


def entry(kind, shape, start, end):
    return dict(dtype=kind, shape=shape, data_offsets=[start, end])


def packet(header, payload=b''):
    if not isinstance(header, bytes):
        header = json.dumps(header, separators=(',', ':')).encode()
    return struct.pack('<Q', len(header)) + header + payload


class TensorReader(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.a, self.b = (Path(tmp.name) / name for name in ('a', 'b'))
        self.good = packet({'x': entry('U8', [2], 0, 2)}, b'AB')
        self.a.write_bytes(self.good)

    def test_numeric_json_is_finite_and_unique_at_every_level(self):
        self.assertEqual(parse_json(b'{"a":[1e-300, -0.5]}'), {'a': [1e-300, -0.5]})
        for raw in (b'[]', b'null', b'{}{}', b'{"a":1,"a":2}', b'{"a":{"b":1,"b":1}}',
                    b'{"a":NaN}', b'{"a":Infinity}', b'{"a":-Infinity}',
                    b'{"a":1e309}', b'{"a":[-1e400]}', b'{"a":"\xff"}'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                parse_json(raw)

    def test_conflicting_inventory_alias_cannot_silently_replace_a_digest(self):
        pinned = sha256(self.good).hexdigest()
        with self.assertRaises(ValueError):
            with SafeTensorSet([self.a], expected={str(self.a): '0'*64, self.a: pinned}):
                pass

    def test_shard_coverage_hashing_and_detached_reads(self):
        other = packet({'y': entry('I16', [2], 0, 4)}, struct.pack('<hh', -1234, 4231))
        self.b.write_bytes(other)
        expected = {self.a: sha256(self.good).hexdigest(), str(self.b): sha256(other).hexdigest()}
        with SafeTensorSet([self.b, self.a], expected=expected) as r:
            self.assertEqual(r.hashed_bytes, len(self.good) + len(other))
            self.assertEqual(set(r), {'x', 'y'})
            self.assertEqual(len(r), 2)
            self.assertIn('x', r)
            self.assertEqual(r.bytes_read, 0)
            x, y = r['x'], r['y']
            self.assertEqual(r.bytes_read, 6)
            with self.assertRaises(KeyError):
                r['absent']
        r.close()
        with self.assertRaises(ValueError):
            r['x']
        with self.assertRaises(ValueError):
            with r:
                pass
        self.a.unlink()
        self.b.unlink()
        np.testing.assert_array_equal(x, [65, 66])
        np.testing.assert_array_equal(y, [-1234, 4231])

    def test_reject_bad_shards_and_release_earlier_handles(self):
        digest = sha256(self.good).hexdigest()
        self.b.write_bytes(self.good)
        for paths, pins in (([], None), ([self.a, self.a], None), ([self.a, self.b], None),
                            ([self.a], {}), ([self.a], {self.a: digest, self.b: digest}),
                            ([self.a], {self.a: 'f'*64}), ([self.a.parent], None)):
            with self.subTest(paths=paths, pins=pins), self.assertRaises(ValueError):
                with SafeTensorSet(paths, expected=pins):
                    pass
        self.b.write_bytes(self.good[:-1])
        opened = []
        original = Path.open

        def track(path, *args, **kwargs):
            opened.append(original(path, *args, **kwargs))
            return opened[-1]

        with patch.object(Path, 'open', track), self.assertRaises(ValueError):
            SafeTensorSet([self.a, self.b])
        self.assertEqual(len(opened), 2)
        self.assertTrue(all(f.closed for f in opened))

    def test_every_dtype_against_little_endian_struct_bytes(self):
        # Format, wire values, NumPy type and mathematical result.
        cases = {
            'BOOL': ('B', [0, 1], np.bool_, [False, True]),
            'BF16': ('H', [0x3fc0, 0xc030], np.float32, [1.5, -2.75]),
            'F16': ('e', [-1.25, 65504.], np.float16, [-1.25, 65504.]),
            'F32': ('f', [-2.5, 2**-120], np.float32, [-2.5, 2**-120]),
            'F64': ('d', [-1e200, 1e-200], np.float64, [-1e200, 1e-200]),
        }
        for bits, fmt in ((8, 'b'), (16, 'h'), (32, 'i'), (64, 'q')):
            signed = [-(2**(bits-1)), 2**(bits-1)-1]
            unsigned = [1, 2**bits-1]
            cases[f'I{bits}'] = (fmt, signed, getattr(np, f'int{bits}'), signed)
            cases[f'U{bits}'] = (fmt.upper(), unsigned, getattr(np, f'uint{bits}'), unsigned)
        self.assertEqual(set(cases), set(DTYPES))
        header = {'__metadata__': {'format': 'test'}}
        raw = bytearray()
        for kind, (fmt, wire, _, _) in cases.items():
            body = struct.pack('<2' + fmt, *wire)
            header[kind] = entry(kind, [2], len(raw), len(raw) + len(body))
            raw.extend(body)
        self.a.write_bytes(packet(header, raw))
        with SafeTensorSet([self.a]) as r:
            for k, (_, _, dtype, expected) in cases.items():
                with self.subTest(dtype=k):
                    self.assertEqual(r.dtype(k), k)
                    values = r[k]
                    self.assertFalse(values.flags.writeable)
                    self.assertEqual(values.dtype, dtype)
                    self.assertEqual(values.tolist(), expected)
            self.assertEqual(r.bytes_read, len(raw))

    def test_mlx_null_metadata_reverse_file_order_and_slice_budget(self):
        # Two real-sized rank-four factors with header order unlike payload order.
        n = 2048 * 4
        header = {'__metadata__': None, 'cal10_0_0': entry('F32', [2048, 4], 4*n, 8*n),
                  'cal10_0_1': entry('F32', [4, 2048], 0, 4*n)}
        self.a.write_bytes(packet(header, struct.pack(f'<{2*n}f', *range(2*n))))
        with SafeTensorSet([self.a], max_bytes=16) as r:
            self.assertEqual(r.shape('cal10_0_1'), (4, 2048))
            self.assertEqual(r.hashed_bytes, 0)
            with self.assertRaises(ValueError):
                r['cal10_0_0']
            with self.assertRaises(ValueError):
                r.slice('cal10_0_1', 0)
            self.assertEqual(r.bytes_read, 0)
            np.testing.assert_array_equal(r.slice('cal10_0_0', 2047), range(2*n-4, 2*n))
            value = r.slice('cal10_0_1', (3, 5))
            self.assertEqual(value.shape, ())
            self.assertEqual(value.item(), 3*2048+5)
            self.assertEqual(r.bytes_read, 20)

    def test_budget_counts_decoded_bf16_and_blocks_invalid_indices(self):
        self.a.write_bytes(packet({'x': entry('BF16', [2, 1], 0, 4)}, b'\x80\x3f\x00\x40'))
        for limit in (True, 1.0, 0, -1):
            with self.subTest(limit=limit), self.assertRaises(ValueError):
                SafeTensorSet([self.a], max_bytes=limit)
        with SafeTensorSet([self.a], max_bytes=4) as r:
            with self.assertRaises(ValueError):
                r['x']
            for i in (-1, 2, 1.0, True, None, slice(None), (1, 1), (0, 0, 0)):
                with self.subTest(index=i), self.assertRaises(ValueError):
                    r.slice('x', i)
            self.assertEqual(r.bytes_read, 0)
            self.assertEqual(r.slice('x', 1).tolist(), [2.0])
            self.assertEqual(r.bytes_read, 2)

    def test_empty_axes_and_scalar(self):
        self.a.write_bytes(packet({'x': entry('F32', [0, 3], 0, 0),
                                   's': entry('I8', [], 0, 1)}, b'\xff'))
        with SafeTensorSet([self.a]) as r:
            self.assertEqual(r['x'].shape, (0, 3))
            self.assertEqual(r['s'].item(), -1)
            with self.assertRaises(ValueError):
                r.slice('s', 0)

    def test_reject_header_and_payload_corruption(self):
        item = entry('U8', [2], 0, 2)
        bad = [b'', b'\x02', b'\xff'*8, self.good[:-1], self.good + b'X', packet({}),
               packet({'__metadata__': {'n': 4}, 'x': item}, b'AB'),
               packet({'x': item, 'y': entry('U8', [1], 1, 2)}, b'AB'),
               packet({'x': item, 'y': entry('U8', [1], 3, 4)}, b'ABCD'),
               packet({'': item}, b'AB'), packet({'x': {**item, 'other': 0}}, b'AB')]
        for key, values in [('dtype', ['Q4', 42]), ('shape', [[True], [-2], [3], [2]*33,
                                                                [2**40], [2**31, 2**31, 0]]),
                            ('data_offsets', [[False, 2], [-1, 1], [1], [2, 0], [0, 3]])]:
            bad.extend(packet({'x': {**item, key: v}}, b'AB') for v in values)
        for i, raw in enumerate(bad):
            self.a.write_bytes(raw)
            with self.subTest(case=i), self.assertRaises(ValueError):
                with SafeTensorSet([self.a]):
                    pass

    def test_invalid_floats_and_noncanonical_boolean_on_read(self):
        for kind, bits in [('BOOL', b'\x02'), ('F16', b'\x00\x7c'), ('BF16', b'\xc0\x7f'),
                           ('F32', struct.pack('<f', np.nan)), ('F64', struct.pack('<d', -np.inf))]:
            self.a.write_bytes(packet({'x': entry(kind, [1], 0, len(bits))}, bits))
            with self.subTest(kind=kind), SafeTensorSet([self.a]) as r:
                with self.assertRaises(ValueError):
                    r['x']

    def test_drift_between_reads_even_when_file_length_is_unchanged(self):
        with SafeTensorSet([self.a], expected={self.a: sha256(self.good).hexdigest()}) as r:
            stable = r['x']
            self.a.write_bytes(self.good[:-2] + b'CD')
            os.utime(self.a, (1_500_000_000, 1_500_000_000))
            with self.assertRaises(ValueError):
                r.slice('x', 1)
            self.assertEqual(r.bytes_read, 2)
            self.assertEqual(stable.tolist(), [65, 66])

    def test_change_during_read_is_detected_before_return(self):
        # Change only the timestamp, after the OS read and before the return.
        with self.a.open('rb') as raw:
            original = raw.read

            def change(n):
                chunk = original(n)
                os.utime(self.a, (1_500_000_000, 1_500_000_000))
                return chunk

            with patch.object(Path, 'open', return_value=raw), SafeTensorSet([self.a]) as r:
                with patch.object(raw, 'read', change), self.assertRaises(ValueError):
                    r['x']
                self.assertEqual(r.bytes_read, 0)
