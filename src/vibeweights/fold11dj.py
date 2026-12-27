"""Compile a two-candidate lexical preference and its single-label sensitivity.

The intervals cover the stated linear learner with fixed inputs, not semantic
truth, mistaken tokenization or changes to the teaching vocabulary.
"""
from hashlib import sha256
import json
from pathlib import Path
import re
from types import MappingProxyType

import numpy as np

from .exact11de import _words
from .native11cr import encode_words
from .roles11dg import RoleReader
from .tensor11cn import parse_json


LIMIT = 1 << 20
EPS = 1e-9


def _matrix(x):
    if (not isinstance(x, np.ndarray) or x.ndim != 2 or not x.size or x.dtype.kind not in 'fiu'
            or not np.isfinite(x).all()):
        raise ValueError('expected a finite matrix')
    return x.astype(float, copy=False)


def fit(x, y):
    """Signed columns, one per lesson. The offset cancels in a word difference."""
    x = _matrix(x)
    if (not isinstance(y, np.ndarray) or y.shape != (len(x),) or y.dtype.kind not in 'fiu'
            or not np.isin(y, (-1, 1)).all() or len(set(y)) != 2):
        raise ValueError('expected both signed lesson classes')
    with np.errstate(over='raise', invalid='raise', divide='raise'):
        z = x-x.mean(axis=0)
        scale = np.sqrt((z*z).sum(axis=1).mean())
        if not scale > 0:
            raise ValueError('degenerate lessons')
        z /= scale
        weights = np.linalg.solve(z @ z.T + .1*np.eye(len(z)), z).T
        weights *= y[None, :]/scale
    if not np.isfinite(weights).all():
        raise ValueError('unstable lesson matrix')
    return weights


def project(rows, weights):
    """Flipping label i subtracts twice contribution i. Zero includes no change."""
    rows, weights = _matrix(rows), _matrix(weights)
    with np.errstate(over='raise', invalid='raise'):
        parts = rows @ weights
        scores = parts.sum(axis=1)
        result = np.column_stack((scores, np.minimum(0., -2*parts.max(axis=1)),
                                  np.maximum(0., -2*parts.min(axis=1))))
    if not np.isfinite(result).all():
        raise ValueError('nonfinite projection')
    return result


def choose(a, b, stable=True):
    """1 for left, -1 for right, None for unresolved. No preference on ties."""
    if type(stable) is not bool:
        raise ValueError('explicit stability flag required')
    for v in (a, b):
        if (not isinstance(v, np.ndarray) or v.shape != (3,) or v.dtype.kind != 'f'
                or not np.isfinite(v).all() or not v[1] <= 0 <= v[2]):
            raise ValueError('invalid score bounds')
    gap = float(a[0])-float(b[0])
    low = gap+float(a[1])-float(b[2]) if stable else gap
    high = gap+float(a[2])-float(b[1]) if stable else gap
    if not np.isfinite([low, high]).all():
        raise ValueError('score overflow')
    return 1 if low > EPS else -1 if high < -EPS else None


def pack(words, data):
    _words(words)
    if (not isinstance(data, np.ndarray) or data.shape != (len(words), 3)
            or data.dtype != np.dtype('float64') or not np.isfinite(data).all()
            or np.any(data[:, 1] > 0) or np.any(data[:, 2] < 0)):
        raise ValueError('invalid projection')
    header = json.dumps(dict(schema='vw-dj-1', words=words), separators=(',', ':')).encode()
    blob = len(header).to_bytes(4, 'little') + header + data.astype('<f8', copy=False).tobytes()
    if len(blob) >= LIMIT:
        raise ValueError('oversized lexical head')
    return blob


class Preference:
    """Optional extension only for the two-candidate protocol of DJ."""
    def __init__(self, path, digest):
        path = Path(path)
        if path.is_symlink() or not path.is_file():
            raise ValueError('local package required')
        with path.open('rb') as f:
            blob = f.read(LIMIT)
        if (not 4 < len(blob) < LIMIT or sha256(blob).hexdigest() != digest):
            raise ValueError('invalid package digest or length')
        start = 4+int.from_bytes(blob[:4], 'little')
        if not 4 < start < len(blob):
            raise ValueError('invalid header length')
        info = parse_json(blob[4:start])
        if type(info) is not dict or info.get('schema') != 'vw-dj-1':
            raise ValueError('unknown lexical head')
        words = info.get('words')
        self.ranks = MappingProxyType(_words(words))
        self.rows = np.frombuffer(blob, '<f8', offset=start).reshape(-1, 3)
        if pack(words, self.rows) != blob:
            raise ValueError('noncanonical projection')

    def score(self, word):
        if type(word) is not str or not re.fullmatch('[a-z]{1,64}', word):
            raise ValueError('expected one lowercase English word')
        return self.rows[encode_words(self.ranks, word)].mean(axis=0)

    def discover(self, reader, text, names, *, stable=True):
        """One of two possible predicates is guaranteed by the caller in this lab."""
        if not isinstance(reader, RoleReader) or type(text) is not str or type(stable) is not bool:
            raise ValueError('expected role reader, text and Boolean mode')
        candidates = [w for w in text.split() if re.fullmatch('[a-z]+', w)
                      and w[-1] in reader.endings and w not in reader.background]
        if len(candidates) != 2:
            return reader.discover(text, names)
        if any(len(w) > 64 for w in candidates):
            return None
        a, b = candidates
        direction = choose(self.score(a), self.score(b), stable)
        if direction is None:
            return None
        return reader.read(text, names, a if direction == 1 else b)
