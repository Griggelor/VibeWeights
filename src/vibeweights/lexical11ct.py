"""Direct contraction of an embedding table into task-specific lexical heads."""
from hashlib import sha256
import json
from pathlib import Path
import re
import struct

import numpy as np

from .native11cr import EMBED, R2, encode_words, DIGESTS, BACKBONE, TOKENIZER
from .tensor11cn import parse_json
from .environment import Signal, identifier


_MAX_HEADER = 8 << 20
_MAX_PACKAGE = 64 << 20


def _header(names, tokens):
    # Project and pack share the loader's limits, including the length prefix.
    weights = 4 * len(names) * len(tokens)
    if 4 + weights > _MAX_PACKAGE or sum(map(len, tokens)) > _MAX_HEADER:
        raise ValueError('lexical package exceeds budget')
    meta = dict(schema='11ct-1', revision=R2, embedding=DIGESTS[BACKBONE],
                ranks=DIGESTS[TOKENIZER], names=names, tokens=tokens)
    body = json.dumps(meta, separators=(',', ':')).encode()
    if len(body) > _MAX_HEADER or 4 + len(body) + weights > _MAX_PACKAGE:
        raise ValueError('lexical package exceeds budget')
    return struct.pack('<I', len(body)) + body


def _word(text):
    if (not isinstance(text, str) or not 1 <= len(text) <= 128 or
            not re.fullmatch(' ?[A-Za-z]+( [A-Za-z]+)*', text)):
        raise ValueError('expected unpunctuated English words of length 1..128')
    return text


def project(lexicon, heads):
    """Fold into four (or more) columns. No model-specific parameter labels at runtime."""
    names = tuple(heads)
    if not names or len(names) > 256:
        raise ValueError('empty or oversized head set')
    columns = [np.asarray(heads[identifier(k)]) for k in names]
    if any(v.dtype.kind not in 'fiu' or v.shape not in ((2048,), (2048, 1)) for v in columns):
        raise ValueError('expected real embedding directions')
    directions = np.column_stack(columns).astype(float)
    if directions.shape != (2048, len(names)) or not np.isfinite(directions).all():
        raise ValueError('expected one finite vector of length 2048 per head')
    # BPE only merges contiguous bytes, hence all intermediate tokens of any
    # supported word survive this filter. Preserve their original rank ordering.
    ordered = sorted((i, token) for token, i in lexicon.ranks.items()
                     if re.fullmatch(b' ?[A-Za-z]+| ', token))
    if not ordered:
        raise ValueError('no usable words')
    if (any(type(i) is not int for i, _ in ordered)
            or any(a[0] == b[0] for a, b in zip(ordered, ordered[1:]))):
        raise ValueError('invalid or duplicate token ranks')
    vocab = [token.decode('ascii') for _, token in ordered]
    _header(names, vocab)
    ids = np.array([i for i, _ in ordered])
    table = np.empty((len(ids), len(names)), dtype='<f4')
    errors = changes = 0
    worst = 0.
    reader = lexicon.tensors
    n = reader.shape(EMBED+'.weight')[0]
    if ids[0] < 0 or ids[-1] >= n or any(reader.shape(EMBED+'.'+key) != (n, width)
            for key, width in [('weight', 512), ('scales', 32), ('biases', 32)]):
        raise ValueError('incompatible embedding dimensions')
    for start in range(0, n, 1024):
        stop = min(n, start+1024)
        lo, hi = np.searchsorted(ids, (start, stop))
        if hi == lo:
            continue
        take = ids[lo:hi]-start
        w, s, b = [reader.rows(EMBED+'.'+key, start, stop)[take]
                   for key in ('weight', 'scales', 'biases')]
        if w.dtype != np.uint32 or s.dtype != np.float32 or b.dtype != np.float32:
            raise ValueError('expected U32 and BF16 affine parameters')
        dense = w.astype('<u4', copy=False).view(np.uint8).reshape(len(take), 32, 64)
        x = dense.astype(np.float32)*s[..., None]+b[..., None]
        table[lo:hi] = x.reshape(len(take), -1).astype(float) @ directions
        # The second path separates affine code and intercept before summation.
        code = np.stack([(w >> shift) & 255 for shift in (0, 8, 16, 24)], axis=-1)
        code = code.reshape(len(take), 32, 64).astype(float)
        basis = directions.reshape(32, 64, len(names))
        dot = np.einsum('ijk,jkl->ijl', code, basis)
        ref = np.einsum('ij,ijl->il', s, dot) + b.astype(float) @ basis.sum(axis=1)
        delta = np.abs(table[lo:hi]-ref)
        worst = max(worst, float(np.linalg.norm(delta)/max(1e-14, np.linalg.norm(ref))))
        changes += int(np.count_nonzero(np.sign(ref) != np.sign(table[lo:hi])))
        errors += int(np.count_nonzero(~np.isfinite(table[lo:hi])))
    if errors or not worst < 1e-4:
        raise ValueError('embedding projection failed')
    return LexicalHeads(names, vocab, table), dict(
        tokens=len(vocab), source_rows=n, weights=table.nbytes, relative_error=worst,
        sign_changes=changes, entries=table.size)


class LexicalHeads:
    """A portable, closed set of directions. No original token embeddings needed."""
    def __init__(self, names, vocabulary, table):
        if (not names or not 1 <= len(names) <= 256 or len(set(names)) != len(names)
                or table.shape != (len(vocabulary), len(names)) or table.dtype != np.dtype('<f4')
                or not np.isfinite(table).all()):
            raise ValueError('invalid lexical head table')
        self.names = tuple(identifier(k) for k in names)
        self.ranks = {}
        for i, token in enumerate(vocabulary):
            if (not isinstance(token, str) or not re.fullmatch(' ?[A-Za-z]+| ', token)
                    or token.encode() in self.ranks):
                raise ValueError('invalid vocabulary')
            self.ranks[token.encode()] = i
        if not all(bytes([v]) in self.ranks for v in b' ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'):
            raise ValueError('incomplete word alphabet')
        self.table = np.frombuffer(table.tobytes(), '<f4').reshape(table.shape)

    def scores(self, word):
        ids = encode_words(self.ranks, _word(word))
        return self.table[ids].mean(axis=0, dtype=np.float64)

    def predict(self, topic, word):
        score = self.scores(word)[self.names.index(topic)]
        return 0 if abs(score) <= 1e-10 else int(np.sign(score))

    def pack(self):
        tokens = [key.decode('ascii') for key in self.ranks]
        return _header(self.names, tokens) + self.table.tobytes()

    @classmethod
    def load(cls, path, digest):
        with Path(path).open('rb') as f:
            raw = f.read(_MAX_PACKAGE+1)
        if not 4 < len(raw) <= _MAX_PACKAGE or sha256(raw).hexdigest() != digest:
            raise ValueError('bad lexical package')
        n = struct.unpack_from('<I', raw)[0]
        if not 0 < n <= min(len(raw)-4, _MAX_HEADER):
            raise ValueError('bad lexical header')
        meta = parse_json(raw[4:n+4])
        names, tokens = meta.pop('names', None), meta.pop('tokens', None)
        if (meta != dict(schema='11ct-1', revision=R2, embedding=DIGESTS[BACKBONE],
                         ranks=DIGESTS[TOKENIZER]) or type(tokens) is not list
                or type(names) is not list or any(type(k) is not str for k in names)
                or len(raw) != 4+n+4*len(names)*len(tokens)):
            raise ValueError('wrong lexical origin or dimensions')
        return cls(names, tokens, np.frombuffer(raw, '<f4', offset=n+4).reshape(len(tokens), len(names)))


class LexicalExpert:
    """Scoped word evidence for the existing Environment, with external release checks."""
    def __init__(self, instance, heads, topic, scope='lab'):
        if topic == 'word':
            raise ValueError('reserved lexical input topic')
        if topic not in heads.names:
            raise ValueError('unknown topic')
        self.id, self.scope = identifier(instance), identifier(scope)
        self.heads, self.topic = heads, identifier(topic)
        self.out = identifier('ct.'+topic)

    def relevant(self, snapshot):
        topics = {s.topic for s in snapshot if s.scope == self.scope}
        return 'ct.word' in topics and self.out not in topics

    def forward(self, snapshot):
        if not self.relevant(snapshot):
            return ()
        data, = [s.values for s in snapshot if s.scope == self.scope and s.topic == 'ct.word']
        if any(type(x) is not int or not 0 <= x < 128 for x in data):
            raise ValueError('invalid ASCII signal')
        answer = self.heads.predict(self.topic, bytes(data).decode('ascii'))
        return (Signal(self.scope, self.out, (answer,)),) if answer else ()
