"""On-demand contextual evidence from one detached R2 block, with separate readouts."""
from hashlib import sha256
import json
from pathlib import Path
import re
import struct

import numpy as np

from .environment import Signal, identifier
from .front11cy import Front
from .tensor11cn import parse_json


_WIDTH = 4096
_LIMIT = 1024 + 8*(_WIDTH+1)*16


def _digest(value):
    if not isinstance(value, str) or not re.fullmatch('[a-f0-9]{64}', value):
        raise ValueError('invalid SHA256')
    return value


def _normalize(rows):
    a = np.asarray(rows)
    if a.ndim != 2 or a.shape[1] != _WIDTH or a.dtype.kind not in 'iuf':
        raise ValueError('expected dense numeric rows')
    a = a.astype(float)
    if not np.isfinite(a).all():
        raise ValueError('nonfinite feature')
    scale = np.max(np.abs(a), axis=1, keepdims=True)
    a /= np.where(scale == 0, 1, scale)
    lengths = np.linalg.norm(a, axis=1, keepdims=True)
    return a / np.where(lengths == 0, 1, lengths)


class Reader:
    """Compact a centered ridge fit to one affine map applied after normalization."""

    def __init__(self, name, origin, matrix):
        self.name = identifier(name)
        identifier('db.ask.'+name)
        self.origin = _digest(origin)
        if (matrix.ndim != 2 or matrix.shape[0] != _WIDTH+1
                or not 2 <= matrix.shape[1] <= 16 or not np.isfinite(matrix).all()):
            raise ValueError('invalid reader')
        self.weights = np.frombuffer(matrix.astype('<f8', copy=False).tobytes(), '<f8').reshape(matrix.shape)

    @classmethod
    def fit(cls, name, origin, x, labels):
        rows = _normalize(x)
        if isinstance(labels, (tuple, list)) and any(isinstance(v, (bool, np.bool_)) for v in labels):
            raise ValueError('boolean label')
        y = np.asarray(labels)
        if (y.shape != (len(rows),) or y.dtype.kind not in 'iu' or not 2 <= len(rows) <= 4096
                or y.min() != 0 or y.max() > 15 or y.max() < 1
                or len(np.unique(y)) != int(y.max())+1):
            raise ValueError('expected contiguous class labels')
        mean = rows.mean(axis=0)
        rows -= mean
        classes = np.eye(int(y.max())+1)[y]
        coef = np.linalg.solve(rows @ rows.T + .01*np.eye(len(rows)), classes)
        w = rows.T @ coef
        return cls(name, origin, np.vstack((w, -mean @ w)))

    def predict(self, vector):
        row = _normalize(np.asarray(vector)[None])[0]
        scores = row @ self.weights[:-1] + self.weights[-1]
        if not np.isfinite(scores).all():
            raise ArithmeticError('nonfinite decision')
        if np.count_nonzero(scores.max()-scores <= 1e-10) > 1:
            return None
        return int(scores.argmax())

    def pack(self):
        meta = dict(schema='11db-1', origin=self.origin, name=self.name, classes=self.weights.shape[1])
        header = json.dumps(meta, separators=(',', ':')).encode()
        return struct.pack('<I', len(header)) + header + self.weights.tobytes()

    @classmethod
    def load(cls, path, digest):
        with Path(path).open('rb') as f:
            data = f.read(_LIMIT+1)
        if not 4 < len(data) <= _LIMIT or sha256(data).hexdigest() != _digest(digest):
            raise ValueError('wrong reader package')
        n = struct.unpack_from('<I', data)[0]
        if not 0 < n <= 1020 or len(data) <= 4+n:
            raise ValueError('invalid reader header')
        meta = parse_json(data[4:4+n])
        if (type(meta) is not dict or set(meta) != {'schema', 'name', 'origin', 'classes'}
                or meta['schema'] != '11db-1' or type(meta['classes']) is not int
                or not 2 <= meta['classes'] <= 16 or len(data) != 4+n+8*(_WIDTH+1)*meta['classes']):
            raise ValueError('invalid reader structure')
        w = np.frombuffer(data, '<f8', offset=4+n).reshape(_WIDTH+1, meta['classes'])
        return cls(meta['name'], meta['origin'], w)


class Trunk:
    """The host supplies trusted hashes for the complete two-file block."""
    def __init__(self, root, front_pin, mlp_pin):
        raw = bytes.fromhex(_digest(front_pin)+_digest(mlp_pin))
        self.origin = sha256(b'11db-mean-last-v1'+raw).hexdigest()
        self.front = Front(root, dict(depth=1, front=front_pin, mlps=[dict(pin=mlp_pin)]))
        self.calls = self.positions = 0

    def encode(self, text):
        ids = self.front.tokenize(text)
        if len(ids) > 128:
            raise ValueError('single-request token budget exceeded')
        x = self.front.start(ids)
        states = self.front.read(self.front.block(x[None])[1])[0]
        self.calls += 1
        self.positions += len(ids)
        return np.concatenate([states.mean(axis=0), states[-1]])


class ContextExpert:
    """No cross-call activation cache. The Environment controls any publication."""
    def __init__(self, instance, scope, trunk, readers):
        self.id, self.scope = identifier(instance), identifier(scope)
        self.trunk = trunk
        self.readers = tuple(readers)
        if (not self.readers or len({r.name for r in self.readers}) != len(self.readers)
                or any(r.origin != trunk.origin for r in self.readers)):
            raise ValueError('empty, duplicate or incompatible reader selection')

    def _plan(self, snapshot):
        facts = {}
        for item in snapshot:
            if item.scope != self.scope:
                continue
            if item.topic in facts:
                raise ValueError('duplicate scoped item')
            facts[item.topic] = item.values
        selected = [r for r in self.readers if facts.get('db.ask.'+r.name) == (1,)
                    and 'db.out.'+r.name not in facts]
        return facts.get('db.text'), selected

    def relevant(self, snapshot):
        text, readers = self._plan(snapshot)
        return text is not None and bool(readers)

    def forward(self, snapshot):
        raw, readers = self._plan(snapshot)
        if raw is None or not readers:
            return ()
        if not 1 <= len(raw) <= 1024 or any(type(v) is not int or not 0 <= v < 128 for v in raw):
            raise ValueError('invalid ASCII signal')
        text = bytes(raw).decode('ascii')
        if not re.fullmatch(' ?[A-Za-z]+( [A-Za-z]+)*', text):
            raise ValueError('expected English words')
        if any(r.origin != self.trunk.origin for r in readers):
            raise ValueError('reader origin changed')
        vector = self.trunk.encode(text)
        proposals = []
        for reader in readers:
            result = reader.predict(vector)
            if result is not None:
                proposals.append(Signal(self.scope, 'db.out.'+reader.name, (result,)))
        return tuple(proposals)
