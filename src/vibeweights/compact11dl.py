"""Own sparse preference package, including tokenizer ranks and lesson bounds."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from types import MappingProxyType

import numpy as np

from . import bounded11dl as bounded, sparse11dl as sparse
from .exact11de import _words
from .fold11dj import LIMIT
from .native11cr import encode_words
from .tensor11cn import parse_json


def pack(tokens, rows):
    _words(tokens)
    codec = bounded if isinstance(rows, np.ndarray) and rows.dtype == bounded.ROW else sparse
    codec.validate(rows)
    if len(tokens) != len(rows):
        raise ValueError('lexical ranks do not match')
    header = json.dumps(dict(schema='vw-dl-2' if codec is bounded else 'vw-dl-1',
                             tokens=tokens), separators=(',', ':')).encode()
    blob = len(header).to_bytes(4, 'little')+header+rows.tobytes()
    if len(blob) >= LIMIT:
        raise ValueError('oversized sparse head')
    return blob


class SparsePreference:
    codec = sparse
    schema = 'vw-dl-1'

    def __init__(self, path, digest):
        path = Path(path)
        if path.is_symlink() or not path.is_file():
            raise ValueError('local package required')
        with path.open('rb') as f:
            blob = f.read(LIMIT)
        if not 4 < len(blob) < LIMIT or sha256(blob).hexdigest() != digest:
            raise ValueError('unverified head')
        start = 4+int.from_bytes(blob[:4], 'little')
        if not 4 < start < len(blob):
            raise ValueError('invalid header length')
        data = parse_json(blob[4:start])
        if type(data) is not dict or data.get('schema') != self.schema:
            raise ValueError('incompatible head')
        self.ranks = MappingProxyType(_words(data.get('tokens')))
        self.rows = np.frombuffer(blob, self.codec.ROW, offset=start)
        if pack(data['tokens'], self.rows) != blob:
            raise ValueError('noncanonical sparse head')

    def _ids(self, word):
        if type(word) is not str or not re.fullmatch('[a-z]{1,64}', word):
            raise ValueError('expected lowercase word')
        return encode_words(self.ranks, word)

    def score(self, word):
        return self.codec.decode(self.rows[self._ids(word)])

    def cancelled(self, left, right):
        """Cancel identical token mass in both words before combining intervals."""
        a, b = self._ids(left), self._ids(right)
        # Up to 64*64 occurrences. All index arithmetic is integer.
        u, v = Counter(a*len(b)), Counter(b*len(a))
        if not (u.keys() & v.keys()):
            return sparse.choose(self.score(left), self.score(right))
        residual = u-v
        if not residual:
            return None
        mass = residual.total()

        def reduce(ids, remaining):
            score = float(self.rows['score'][ids].mean(dtype=np.float64))
            _, lo, hi = self.codec.decode(self.rows[list(remaining.elements())])
            # Both residuals have the same mass and denominator.
            factor = mass/(len(a)*len(b))
            def bound(x, direction):
                scale = np.where(x < 0, np.nextafter(factor, -direction),
                                 np.nextafter(factor, direction))
                return np.nextafter(x*scale, direction)
            return score, bound(lo, -np.inf), bound(hi, np.inf)

        return sparse.choose(reduce(a, residual), reduce(b, v-u))

    def select(self, left, right):
        decision = sparse.choose(self.score(left), self.score(right))
        return None if decision is None else left if decision == 1 else right


class BoundedPreference(SparsePreference):
    codec = bounded
    schema = 'vw-dl-2'
