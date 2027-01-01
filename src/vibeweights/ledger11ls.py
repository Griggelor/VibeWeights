"""PT11LS. Local LO checkpoint with an LP hard track and live impulses.

For trusted local laboratory snapshots only. Checksums catch corruption, not
forgery or rollback to an older complete checkpoint. Earlier copies persist.
Canonical LP bytes assume the same NumPy and compression environment.
"""
from hashlib import sha256
import json
from struct import Struct
from zipfile import BadZipFile
from zlib import error as ZlibError

import numpy as np

from . import compact11lp as lp
from .upgrades11lo import Ledger, Upgrade


_MAGIC = b'vw-ledger-ls-1\n'
_LENGTHS = Struct('<QQ')  # canonical JSON length, LP length, then fixed-size deltas
_DIGEST = sha256().digest_size


def _json(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('ascii')


def _binding(space, origin, version, delta):
    key = sha256(_json([space, origin, version]))
    key.update(delta)
    return key.hexdigest()


def dump(ledger):
    """Write only the hard track, active revisions and revoked version floors."""
    if type(ledger) is not Ledger:
        raise ValueError('expected an LO ledger')
    local = lp.dump(ledger.local)
    active, deltas = [], []
    for item in ledger.active:
        delta = item.delta.astype('<f8', copy=False).tobytes()
        active.append((item.origin, item.version,
                       _binding(ledger.space, item.origin, item.version, delta)))
        deltas.append(delta)
    meta = _json(dict(space=ledger.space, active=active, revoked=ledger._revoked))
    body = b''.join((_MAGIC, _LENGTHS.pack(len(meta), len(local)), meta, local, *deltas))
    return body + sha256(body).digest()


def load(raw, space):
    """Restore a checkpoint only for the expected feature and class space."""
    start = len(_MAGIC) + _LENGTHS.size
    if (type(raw) is not bytes or len(raw) < start + _DIGEST or not raw.startswith(_MAGIC)
            or sha256(raw[:-_DIGEST]).digest() != raw[-_DIGEST:]):
        raise ValueError('invalid LS checkpoint binding')
    n, m = _LENGTHS.unpack_from(raw, len(_MAGIC))
    end = start + n + m
    if not n or not m or end > len(raw) - _DIGEST:
        raise ValueError('invalid LS lengths')
    meta = json.loads(raw[start:start+n].decode('ascii'))
    if (type(meta) is not dict or set(meta) != {'space', 'active', 'revoked'}
            or type(space) is not str or meta['space'] != space
            or type(meta['active']) is not list or type(meta['revoked']) is not list
            or any(type(entry) is not list or len(entry) != 3 for entry in meta['active'])
            or any(type(entry) is not list or len(entry) != 2 for entry in meta['revoked'])):
        raise ValueError('invalid LS inventory or space')
    try:
        local = lp.load(raw[start+n:end])
    except (BadZipFile, EOFError, TypeError, ZlibError) as error:
        raise ValueError('invalid LS local packet') from error
    shape = local.signed.shape[::2]
    size = shape[0] * shape[1] * 8
    if len(raw) - _DIGEST - end != size * len(meta['active']):
        raise ValueError('wrong LS impulse inventory size')
    active = []
    for origin, version, digest in meta['active']:
        data = raw[end:end+size]
        if _binding(space, origin, version, data) != digest:
            raise ValueError('invalid LS impulse binding')
        delta = np.frombuffer(data, dtype='<f8').reshape(shape).astype(np.float64, copy=False)
        active.append(Upgrade(origin, version, delta))
        end += size
    result = Ledger(local, space, tuple(active), tuple(map(tuple, meta['revoked'])))
    # LO checks shape, uniqueness, order and revision floors. Re-encoding also
    # catches duplicate JSON keys, negative zero and surplus bytes inside LP.
    if dump(result) != raw:
        raise ValueError('noncanonical LS checkpoint')
    return result
