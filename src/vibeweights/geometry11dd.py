"""Keep every embedding coordinate for a lowercase lexical relation head."""
from hashlib import sha256
import json
from pathlib import Path
import re
import struct

import numpy as np

from .binding11dc import Binding, LIMIT, unit
from .native11cr import R2, encode_words
from .tensor11cn import parse_json


def _width(bits):
    if type(bits) is not int or not 2 <= bits <= 8:
        raise ValueError('unsupported code width')
    return 256*(bits+1)


def _require(x, width, dtype):
    if (not isinstance(x, np.ndarray) or x.ndim != 2 or x.dtype != dtype
            or not 1 <= len(x) <= 256 or x.shape[1] != width):
        raise ValueError('invalid embedding batch')


def pack_rows(x, bits):
    width = _width(bits)
    _require(x, 2048, np.float32)
    if not np.isfinite(x).all():
        raise ValueError('nonfinite embeddings')
    y = x.reshape(-1, 32, 64)
    lo, hi = y.min(axis=2), y.max(axis=2)
    levels = (1 << bits)-1
    with np.errstate(over='raise', invalid='raise', divide='raise'):
        scale = np.where(hi == lo, 1, (hi-lo)/levels)
        if np.any(scale <= 0):
            raise ValueError('unrepresentable scale')
        q = np.rint((y-lo[:, :, None])/scale[:, :, None]).clip(0, levels).astype('u1')
    payload = (q.reshape(len(x), 2048, 1) >> np.arange(bits, dtype='u1')) & 1
    out = np.empty((len(x), width), dtype='u1')
    out[:, :128] = np.ascontiguousarray(lo, dtype='<f4').view('u1')
    out[:, 128:256] = np.ascontiguousarray(scale, dtype='<f4').view('u1')
    out[:, 256:] = np.packbits(payload.reshape(len(x), -1), axis=1, bitorder='little')
    return out


def _params(rows):
    header = np.ascontiguousarray(rows[:, :256]).view('<f4')
    if not np.isfinite(header).all() or np.any(header[:, 32:] <= 0):
        raise ValueError('invalid affine group')
    return header[:, :32], header[:, 32:]


def unpack_rows(rows, bits):
    _require(rows, _width(bits), np.uint8)
    lo, scale = _params(rows)
    payload = np.unpackbits(rows[:, 256:], axis=1, bitorder='little')
    codes = payload.reshape(len(rows), 2048, bits) @ (2**np.arange(bits, dtype='u1'))
    with np.errstate(over='raise', invalid='raise'):
        dense = codes.reshape(-1, 32, 64)*scale[:, :, None] + lo[:, :, None]
    return dense.reshape(-1, 2048)


def _header(words):
    if (not isinstance(words, list) or not 26 <= len(words) <= 120000
            or any(type(w) is not str or not re.fullmatch('[a-z]+', w) for w in words)
            or len(set(words)) != len(words) or not set('abcdefghijklmnopqrstuvwxyz') <= set(words)):
        raise ValueError('invalid alphabet')
    for bits in range(8, 1, -1):
        meta = dict(schema='11dd-1', revision=R2, bits=bits, words=words)
        raw = json.dumps(meta, separators=(',', ':')).encode()
        if len(raw) > 4 << 20:
            raise ValueError('oversized vocabulary')
        if 516+len(raw)+len(words)*_width(bits) <= LIMIT:
            return struct.pack('<I', len(raw))+raw, bits
    raise ValueError('no width fits')


def compress(front, counts):
    if (counts.dtype != np.dtype('<u4') or counts.shape != (32, 4) or not counts.any()
            or any(type(i) is not int or i < 0 or type(w) is not bytes for w, i in front.ranks.items())
            or len(set(front.ranks.values())) != len(front.ranks)):
        raise ValueError('invalid input')
    selected = sorted((i, w.decode('ascii')) for w, i in front.ranks.items() if re.fullmatch(b'[a-z]+', w))
    header, bits = _header([w for _, w in selected])
    out = bytearray(header+counts.tobytes())
    for i in range(0, len(selected), 256):
        ids = [idx for idx, _ in selected[i:i+256]]
        x = front.embeddings(ids)
        if not isinstance(x, np.ndarray) or x.shape != (len(ids), 2048):
            raise ValueError('missing rows')
        out.extend(pack_rows(x, bits).tobytes())
    return bytes(out)


class Geometry(Binding):
    """Same structured decision contract as DC with a different lexical representation."""
    @classmethod
    def load(cls, path, digest):
        with Path(path).open('rb') as f:
            raw = f.read(LIMIT+1)
        if not 516 < len(raw) <= LIMIT or sha256(raw).hexdigest() != digest:
            raise ValueError('bad geometry package')
        n = struct.unpack_from('<I', raw)[0]
        if not 0 < n <= 4 << 20 or 516+n >= len(raw):
            raise ValueError('invalid header length')
        words = parse_json(raw[4:n+4]).get('words')
        header, bits = _header(words)
        width = _width(bits)
        if raw[:4+n] != header or len(raw) != 516+n+len(words)*width:
            raise ValueError('incompatible geometry or schema')
        obj = cls()
        obj.bits = bits
        obj.ranks = {w.encode('ascii'): i for i, w in enumerate(words)}
        obj.counts = np.frombuffer(raw, '<u4', 128, n+4).reshape(32, 4)
        if not obj.counts.any():
            raise ValueError('empty training state')
        obj.table = np.frombuffer(raw, 'u1', offset=n+516).reshape(-1, width)
        _params(obj.table)
        return obj

    def vector(self, verb):
        if type(verb) is not str or not re.fullmatch('[a-z]{1,64}', verb):
            raise ValueError('expected one English verb')
        ids = encode_words(self.ranks, verb)
        return unit(unpack_rows(self.table[ids], self.bits).mean(axis=0, dtype=float))
