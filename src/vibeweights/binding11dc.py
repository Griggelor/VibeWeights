"""Bind two paraphrased predicates before reading a learned five-bit feature map."""
from hashlib import sha256
import json
from pathlib import Path
import re
import struct

import numpy as np

from .native11cr import R2, encode_words
from .tensor11cn import parse_json


LIMIT = 32 << 20


def align(left, right, score):
    """False means straight, True crossed, None genuinely undecided."""
    if len(left) != 2 or len(right) != 2 or len(set(left)) != 2 or len(set(right)) != 2:
        raise ValueError('two distinct verbs per side required')
    a, b = left
    c, d = right
    gap = (score(a, c) + score(b, d)) - (score(a, d) + score(b, c))
    if not np.isfinite(gap):
        raise ValueError('invalid comparison')
    return None if abs(gap) <= 1e-10 else bool(gap < 0)


def _index(rules, facts, question, crossed):
    if (len(rules) != 2 or len(facts) != 2 or type(crossed) is not bool
            or type(question) is not bool):
        raise ValueError('invalid binding form')
    people = {rules[0][0], rules[0][2]}
    matches, signs = [], []
    for (a, _, b, neg), (x, _, y) in zip(rules, facts[::-1] if crossed else facts, strict=True):
        if type(neg) is not bool or a == b or {a, b} != people or people != {x, y}:
            raise ValueError('invalid roles or polarity')
        matches.append((a, b) == (x, y))
        signs.append(neg)
    return sum(int(v) << i for i, v in enumerate([*matches, *signs, question]))


def fit(rows):
    counts = np.zeros((32, 4), dtype='<u4')
    for rules, facts, question, label in rows:
        a, b = [v[1] for v in rules], [v[1] for v in facts]
        if set(a) != set(b) or type(label) is not int or not 0 <= label <= 3:
            raise ValueError('training requires paired identical predicates and valid labels')
        idx = _index(rules, facts, question, align(a, b, lambda x, y: int(x == y)))
        if counts[idx, label] == 2**32-1:
            raise OverflowError('training count exceeded')
        counts[idx, label] += 1
    return counts


def answer(counts, rules, facts, question, crossed):
    if crossed is None:
        return None
    active = np.flatnonzero(counts[_index(rules, facts, question, crossed)])
    return int(active[0]) if len(active) == 1 else None


def unit(x):
    length = np.linalg.norm(x)
    if not np.isfinite(length) or not length > 0:
        raise ValueError('invalid vector')
    return x / length


def compress(front, counts):
    """Use one fixed signed grouping for every rank. Never consult test words."""
    if (counts.shape != (32, 4) or counts.dtype != np.dtype('<u4')
            or not counts.any() or not 1 <= len(front.ranks) <= 120000):
        raise ValueError('bad fit or vocabulary')
    if (any(type(i) is not int or i < 0 or type(t) is not bytes
            or not re.fullmatch(b' ?[A-Za-z]+| ', t) for t, i in front.ranks.items())
            or len(set(front.ranks.values())) != len(front.ranks)
            or not all(bytes([x]) in front.ranks for x in b'abcdefghijklmnopqrstuvwxyz')):
        raise ValueError('incompatible input ranks')
    ranks = sorted((i, word) for word, i in front.ranks.items())
    header = json.dumps(dict(schema='11dc-1', revision=R2,
                            words=[t.decode('ascii') for _, t in ranks]), separators=(',', ':')).encode()
    if not 0 < len(header) <= 4 << 20 or 4+len(header)+counts.nbytes+260*len(ranks) > LIMIT:
        raise ValueError('model exceeds budget')
    rng = np.random.default_rng(11)
    permutation = rng.permutation(2048)
    signs = rng.choice([-1., 1.], 2048).astype('f')
    scales = np.empty(len(ranks), dtype='<f4')
    table = np.empty((len(ranks), 256), dtype='i1')
    for begin in range(0, len(ranks), 512):
        span = slice(begin, begin+512)
        x = front.embeddings([i for i, _ in ranks[span]])
        if (not isinstance(x, np.ndarray) or x.shape != (len(ranks[span]), 2048)
                or x.dtype.kind not in 'fiu' or not np.isfinite(x).all()):
            raise ValueError('invalid embedding rows')
        with np.errstate(over='raise', invalid='raise'):
            y = (x[:, permutation]*signs).reshape(len(x), 256, 8).sum(axis=2)
        peak = np.abs(y).max(axis=1)
        scales[span] = np.where(peak > 0, peak / 127, 1)
        if not np.isfinite(scales[span]).all() or np.any(scales[span] <= 0):
            raise ValueError('unrepresentable scale')
        table[span] = np.rint(y/scales[span, None]).clip(-127, 127).astype('i1')
    return b''.join([struct.pack('<I', len(header)), header, counts.tobytes(),
                     scales.tobytes(), table.tobytes()])


class Binding:
    """Detached lexical geometry and a closed relation head. No contextual weights."""
    @classmethod
    def load(cls, path, digest):
        with Path(path).open('rb') as f:
            raw = f.read(LIMIT+1)
        if not 4 < len(raw) <= LIMIT or sha256(raw).hexdigest() != digest:
            raise ValueError('invalid binding package')
        n = struct.unpack_from('<I', raw)[0]
        if not 0 < n <= 4 << 20 or n+4 >= len(raw):
            raise ValueError('invalid header length')
        meta = parse_json(raw[4:n+4])
        words = meta.pop('words', None)
        if (meta != dict(schema='11dc-1', revision=R2) or type(words) is not list
                or not 1 <= len(words) <= 120000 or len(raw) != 4+n+512+260*len(words)
                or any(type(t) is not str or not re.fullmatch(' ?[A-Za-z]+| ', t) for t in words)
                or len(set(words)) != len(words) or not set('abcdefghijklmnopqrstuvwxyz') <= set(words)):
            raise ValueError('incompatible vocabulary or shape')
        obj = cls()
        obj.ranks = {t.encode('ascii'): i for i, t in enumerate(words)}
        obj.counts = np.frombuffer(raw, '<u4', 128, n+4).reshape(32, 4)
        obj.scales = np.frombuffer(raw, '<f4', len(words), n+516)
        obj.table = np.frombuffer(raw, 'i1', offset=n+516+4*len(words)).reshape(-1, 256)
        if (not obj.counts.any() or np.any(obj.table == -128) or not np.isfinite(obj.scales).all()
                or np.any(obj.scales <= 0)):
            raise ValueError('invalid learned weights')
        return obj

    def vector(self, verb):
        if type(verb) is not str or not re.fullmatch('[a-z]{1,64}', verb):
            raise ValueError('expected one English verb')
        ids = encode_words(self.ranks, verb)
        return unit((self.table[ids].astype(float)*self.scales[ids, None]).mean(axis=0))

    def predict(self, rules, facts, question):
        left, right = tuple(r[1] for r in rules), tuple(f[1] for f in facts)
        vectors = {w: self.vector(w) for w in left+right}
        crossed = align(left, right, lambda a, b: float(vectors[a] @ vectors[b]))
        return answer(self.counts, rules, facts, question, crossed)
