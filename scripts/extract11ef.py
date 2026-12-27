"""Measure two readouts of the frozen R2 prefix on an unlabelled vocabulary."""
from hashlib import sha256
import re

import numpy as np

from vibeweights.front11cy import Front
from vibeweights.native11cr import R2


def _fingerprint(matrix):
    return sha256(matrix.astype('<f8', copy=False).tobytes()).hexdigest()


def extract(folder, words):
    """Pool only suffix positions, retaining the article in the causal context.

    Each word starts a new sequence. MAC counts cover routed MLP experts only.
    """
    if (type(words) is not tuple or not words
            or any(type(w) is not str or not re.fullmatch('[a-z]{1,1020}', w) for w in words)
            or any(a >= b for a, b in zip(words, words[1:]))):
        raise ValueError('expected a sorted tuple of unique lowercase ASCII words')

    from sharing11db import FRONT, MLP
    front = Front(folder, dict(depth=1, front=FRONT, mlps=[dict(pin=MLP)]))
    prefix = front.tokenize('The')
    width = front.cfg['hidden_size']
    inputs = np.empty((len(words), width), dtype=np.float64)
    outputs = np.empty_like(inputs)
    pieces = []
    macs = 0
    for i, word in enumerate(words):
        ids = front.tokenize('The '+word)
        suffix = front.tokenize(' '+word)
        if not prefix or not suffix or ids != prefix + suffix:
            raise ArithmeticError('inconsistent word boundary')
        pieces.append(len(suffix))
        raw = front.embeddings(ids)
        if raw.shape != (len(ids), width) or not np.isfinite(raw).all():
            raise ArithmeticError('invalid embedding rows')
        inputs[i] = raw[len(prefix):].mean(axis=0, dtype=np.float64)
        _, streams, work = front.block(front.start(ids)[None], 0, augmented=False)
        if not (type(work.macs) is int or isinstance(work.macs, np.integer)) or work.macs <= 0:
            raise ArithmeticError('missing routed expert work')
        macs += int(work.macs)
        mixed = front.read(streams)
        if mixed.shape != (1, len(ids), width) or not np.isfinite(mixed).all():
            raise ArithmeticError('invalid block readout')
        outputs[i] = mixed[0, len(prefix):].mean(axis=0, dtype=np.float64)

    trace = dict(front=FRONT, mlp=MLP, revision=R2, depth=1, prefix='The',
                 pooling='suffix-mean', calls=len(words), pieces=pieces,
                 tokens=len(words)*len(prefix)+sum(pieces), macs=macs, routed_macs=macs,
                 words=sha256('\n'.join(words).encode('ascii')).hexdigest(),
                 inputs=_fingerprint(inputs), outputs=_fingerprint(outputs))
    return inputs, outputs, trace
