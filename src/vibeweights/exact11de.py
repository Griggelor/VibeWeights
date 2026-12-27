"""On-demand lowercase embedding rows, preserving the original affine codes."""
import os
from pathlib import Path
import re
import tempfile

import numpy as np

from . import native11cr as cr
from .binding11dc import Binding, answer, unit
from .front11cy import _Subset
from .tensor11cn import SafeTensorSet, parse_json


_FIELDS = {cr.EMBED+'.'+k: spec for k, spec in {
    'weight': ('U32', 512), 'scales': ('BF16', 32), 'biases': ('BF16', 32)}.items()}


def options(counts, rules, facts, query):
    """Check if knowing the alignment can change the conclusion."""
    return tuple(answer(counts, rules, facts, query, flip) for flip in (False, True))


def _words(words):
    if (type(words) is not list or not 26 <= len(words) <= 30000
            or any(type(w) is not str or not re.fullmatch('[a-z]+', w) for w in words)
            or len(set(words)) != len(words) or not set('abcdefghijklmnopqrstuvwxyz') <= set(words)):
        raise ValueError('invalid lowercase alphabet')
    return {w.encode(): i for i, w in enumerate(words)}


def export(lex, counts, path):
    if (counts.dtype != np.dtype('<u4') or counts.shape != (32, 4) or not counts.any()
            or len(set(lex.ranks.values())) != len(lex.ranks)
            or any(type(t) is not bytes or type(i) is not int or i < 0 for t, i in lex.ranks.items())):
        raise ValueError('invalid lexical source')
    selected = sorted((i, t.decode()) for t, i in lex.ranks.items() if re.fullmatch(b'[a-z]+', t))
    words = [w for _, w in selected]
    _words(words)
    source = _Subset(lex.tensors, [i for i, w in selected])
    for key, (_, width) in _FIELDS.items():
        if source.shape(key) != (len(words), width):
            raise ValueError('invalid original width')
    recipe = dict(schema='11de-1', revision=cr.R2, words=words, counts=counts.tolist())
    target = Path(path)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        stage = Path(tmp)/'candidate'
        digest = cr._write(stage, source, list(_FIELDS), recipe)
        with SafeTensorSet([stage], expected={stage: digest}) as check:
            # Compare every original integer code and every BF16 bit before publishing.
            for key in _FIELDS:
                if not np.array_equal(check[key].view('u4'), source[key].view('u4')):
                    raise ArithmeticError('row conversion changed source bits')
        os.link(stage, target)
    return digest


class Exact(Binding):
    def __init__(self, path, digest):
        path = Path(path)
        if path.stat().st_size > 68 << 20:
            raise ValueError('oversized exact head')
        self.source = SafeTensorSet([path], expected={path: digest}, max_bytes=2 << 20)
        try:
            s = self.source
            if (set(s) != set(_FIELDS) | {cr.INFO} or s.dtype(cr.INFO) != 'U8'
                    or len(s.shape(cr.INFO)) != 1):
                raise ValueError('invalid geometry inventory')
            data = parse_json(s[cr.INFO].tobytes())
            self.ranks = _words(data.pop('words', None))
            classes = np.asarray(data.pop('counts', None), dtype=object)
            if (data != dict(schema='11de-1', revision=cr.R2)
                    or classes.shape != (32, 4)
                    or any(type(v) is not int or not 0 <= v < 2**32 for v in classes.flat)
                    or not classes.any()):
                raise ValueError('invalid learned weights')
            self.counts = np.frombuffer(classes.astype('<u4').tobytes(), '<u4').reshape(32, 4)
            for key, (kind, width) in _FIELDS.items():
                if s.dtype(key) != kind or s.shape(key) != (len(self.ranks), width):
                    raise ValueError('invalid exact row storage')
            self.metadata = s.bytes_read
        except BaseException:
            self.close()
            raise

    @classmethod
    def load(cls, path, digest):
        return cls(path, digest)

    def close(self):
        self.source.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    @property
    def payload(self):
        return self.source.bytes_read - self.metadata

    def vector(self, verb):
        if type(verb) is not str or not re.fullmatch('[a-z]{1,64}', verb):
            raise ValueError('expected one English verb')
        ids = cr.encode_words(self.ranks, verb)
        rows = [cr.affine8(self.source, cr.EMBED, 64, i) for i in ids]
        return unit(np.mean(rows, axis=0, dtype=float))
