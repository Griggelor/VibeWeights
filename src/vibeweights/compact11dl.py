"""Own sparse preference package, including tokenizer ranks and lesson bounds."""
from hashlib import sha256
import json
from pathlib import Path
import re
from types import MappingProxyType

import numpy as np

from . import sparse11dl as sparse
from .exact11de import _words
from .fold11dj import LIMIT
from .native11cr import encode_words
from .tensor11cn import parse_json


def pack(tokens, rows):
    _words(tokens)
    sparse.validate(rows)
    if len(tokens) != len(rows):
        raise ValueError('lexical ranks do not match')
    header = json.dumps(dict(schema='vw-dl-1', tokens=tokens), separators=(',', ':')).encode()
    blob = len(header).to_bytes(4, 'little')+header+rows.tobytes()
    if len(blob) >= LIMIT:
        raise ValueError('oversized sparse head')
    return blob


class SparsePreference:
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
        if type(data) is not dict or data.get('schema') != 'vw-dl-1':
            raise ValueError('incompatible head')
        self.ranks = MappingProxyType(_words(data.get('tokens')))
        self.rows = np.frombuffer(blob, sparse.ROW, offset=start)
        if pack(data['tokens'], self.rows) != blob:
            raise ValueError('noncanonical sparse head')

    def score(self, word):
        if type(word) is not str or not re.fullmatch('[a-z]{1,64}', word):
            raise ValueError('expected lowercase word')
        return sparse.decode(self.rows[encode_words(self.ranks, word)])

    def select(self, left, right):
        decision = sparse.choose(self.score(left), self.score(right))
        return None if decision is None else left if decision == 1 else right
