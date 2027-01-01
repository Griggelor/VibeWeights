"""Restart and selective revocation of local LO checkpoints."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np

from vibeweights import compact11lp as lp, ledger11ls as ls, upgrades11lo as lo


SPACE = 'Merkmale/αβγ'
MAGIC = b'vw-ledger-ls-1\n'


def parts(raw):
    n, m = struct.unpack_from('<QQ', raw, len(MAGIC))
    start = len(MAGIC) + 16
    return raw[start:start+n], raw[start+n:start+n+m], raw[start+n+m:-32]


def seal(meta, local, payload):
    if isinstance(meta, dict):
        meta = json.dumps(meta, sort_keys=True, separators=(',', ':')).encode('ascii')
    body = MAGIC + struct.pack('<QQ', len(meta), len(local)) + meta + local + payload
    return body + sha256(body).digest()


def detached(raw, lessons, action):
    # No package installation, donor, earlier lessons or previous process state.
    worker = """
import sys
import numpy as np
from io import BytesIO
sys.path.insert(0, '.')
from lab.ledger11ls import dump, load
from lab.upgrades11lo import Upgrade
space, action = sys.argv[1:]
with np.load(BytesIO(sys.stdin.buffer.read()), allow_pickle=False) as data:
    state = load(data['raw'].tobytes(), space)
    lessons = data['lessons']
for batch in np.split(lessons, lessons.shape[1] // 2, axis=1):
    state = state.advance(batch)
if action == 'revoke':
    state = state.revoke('a')
else:
    try:
        state.apply(Upgrade('a', 3, np.zeros(state.local.signed.shape[::2])), space)
    except ValueError as exc:
        if 'revision' not in str(exc):
            raise
    else:
        raise AssertionError('stale revision revived after restart')
sys.stdout.buffer.write(dump(state))
"""
    buf = BytesIO()
    np.savez(buf, raw=np.frombuffer(raw, dtype='u1'), lessons=lessons)
    with TemporaryDirectory() as work:
        root = Path(work) / 'lab'
        root.mkdir()
        for module in (ls, lo, lp, lo.lg, lo.lg.le):
            source = Path(module.__file__)
            (root / source.name).write_bytes(source.read_bytes())
        return subprocess.run([sys.executable, '-I', '-B', '-W', 'error', '-c', worker, SPACE, action],
                              cwd=work, input=buf.getvalue(), capture_output=True,
                              check=True, timeout=30).stdout


class LedgerPersistence(TestCase):
    def setUp(self):
        rng = np.random.default_rng(1168)
        self.x = rng.integers(1, 150, (3, 26, 43), dtype='i2')
        self.x[:, :, 13:] = 0
        self.base = lo.Ledger.start(self.x[:, :6], SPACE)
        left = np.zeros((43, 3))
        left[41] = [-10., 11., 0.]
        right = np.zeros_like(left)
        right[41:] = [[2., -3., 0.], [1., 0., -5.]]
        self.a = lo.Upgrade('a', 3, left)
        self.b = lo.Upgrade('ß', 9, right)
        self.both = self.base.apply(self.b, SPACE).apply(self.a, SPACE)
        self.raw = ls.dump(self.both)
        self.meta, self.local, self.data = parts(self.raw)

    def test_two_process_restarts_with_revocation_and_ten_lessons(self):
        middle = detached(self.raw, self.x[:, 6:16], 'revoke')
        final = detached(middle, self.x[:, 16:], 'resume')
        state = ls.load(final, SPACE)
        rebuilt = self.base.apply(self.b, SPACE)
        own = self.base
        for lesson in np.split(self.x[:, 6:], 10, axis=1):
            rebuilt = rebuilt.advance(lesson)
            own = own.advance(lesson)
        self.assertEqual(state.student().dump(), rebuilt.student().dump())
        self.assertEqual(state.student().heads().tobytes(), rebuilt.student().heads().tobytes())
        self.assertEqual(state.active, (self.b,))
        clean = ls.load(ls.dump(state.revoke('ß')), SPACE)
        self.assertEqual(clean.student().dump(), own.student().dump())
        self.assertEqual(clean.local.dump(), own.local.dump())
        for stale in (self.a, self.b):
            with self.assertRaisesRegex(ValueError, 'revision'):
                clean.apply(stale, SPACE)
        next_a = lo.Upgrade('a', 4, -self.a.delta)
        fresh = ls.load(ls.dump(clean.apply(next_a, SPACE)), SPACE)
        self.assertEqual(fresh.active, (next_a,))
        self.assertEqual(fresh._revoked, (('ß', 9),))

    def test_canonical_independent_of_order_and_retired_payload(self):
        reverse = self.base.apply(self.a, SPACE).apply(self.b, SPACE)
        self.assertEqual(ls.dump(reverse), self.raw)
        other = self.base.apply(lo.Upgrade('a', 3, -self.a.delta), SPACE).apply(self.b, SPACE)
        gone = ls.dump(self.both.revoke('a'))
        self.assertEqual(gone, ls.dump(other.revoke('a')))
        self.assertEqual(parts(gone)[2], self.b.delta.astype('<f8').tobytes())
        self.assertEqual(self.local, lp.dump(self.base.local))
        retired = ls.dump(self.both.revoke('a').revoke('ß'))
        self.assertEqual(parts(retired)[2], b'')
        self.assertEqual(ls.dump(ls.load(retired, SPACE)), retired)
        self.assertEqual(ls.load(self.raw, SPACE).active, (self.a, self.b))

    def test_corruption_missing_parts_wrong_space_and_stray_bytes(self):
        with self.assertRaisesRegex(ValueError, 'space'):
            ls.load(self.raw, SPACE[::-1])
        for raw in (b'', self.raw[:-1], self.raw + b'x', self.raw[::-1], self.local,
                    seal(self.meta, self.local, self.data[:-1]),
                    seal(self.meta, self.local, self.data + b'x'),
                    seal(self.meta, self.local[:-20], self.data),
                    seal(self.meta, lp.dump(self.both.student()), self.data)):
            with self.assertRaises(ValueError):
                ls.load(raw, SPACE)
        for index in (0, len(MAGIC), 38, self.raw.index(self.local), -33, -1):
            changed = bytearray(self.raw)
            changed[index] ^= 0x40
            with self.assertRaisesRegex(ValueError, 'binding'):
                ls.load(bytes(changed), SPACE)

    def test_swapped_deltas_after_repacking_still_fail(self):
        cut = len(self.data) // 2
        swapped = self.data[cut:] + self.data[:cut]
        with self.assertRaisesRegex(ValueError, 'impulse binding'):
            ls.load(seal(self.meta, self.local, swapped), SPACE)
        meta = json.loads(self.meta)
        meta['active'].reverse()
        with self.assertRaisesRegex(ValueError, 'order'):
            ls.load(seal(meta, self.local, swapped), SPACE)

    def test_reject_bad_revocation_and_noncanonical_packets(self):
        meta = json.loads(self.meta)
        for retired in ([['a', 3]], [['c', True]], [['c', 0]], [['d', 1], ['c', 1]],
                        [['d', 2], ['d', 1]], [['d', 2, 'extra']], ['d1']):
            with self.assertRaises(ValueError):
                ls.load(seal(meta | {'revoked': retired}, self.local, self.data), SPACE)
        for invalid in (meta | {'extra': []}, {'active': meta['active'], 'space': SPACE},
                        meta | {'active': [None]}, meta | {'active': meta['active'][:1]},
                        b' ' + self.meta, b'{"revoked":[],' + self.meta[1:]):
            with self.assertRaises(ValueError):
                ls.load(seal(invalid, self.local, self.data), SPACE)
        with self.assertRaisesRegex(ValueError, 'noncanonical'):
            ls.load(seal(meta, self.local + b'junk', self.data), SPACE)
