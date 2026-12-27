"""Frozen first R2 block for PT11DX. Each candidate gets its name and one token of lookahead."""
from contextlib import contextmanager
import re

import numpy as np

from sharing11db import FRONT, MLP
from vibeweights.front11cy import Front


def _align(front, text, names, verb):
    if not isinstance(names, (list, tuple)) or len(names) != 3:
        raise ValueError('three candidate names required')
    targets = (*names, verb)
    if (any(not isinstance(w, str) or not re.fullmatch('[A-Za-z]+', w) for w in targets)
            or len(set(targets)) != 4):
        raise ValueError('expected distinct ASCII names and predicate')
    ids = front.tokenize(text)
    if len(ids) > 128:
        raise ValueError('single-request token budget exceeded')
    # Preserve the space in each BPE piece. Encoding a bare word in isolation
    # can change both its IDs and the length of the candidate span.
    spans = {}
    parts = []
    for piece in re.findall(' ?[A-Za-z]+', text):
        start = len(parts)
        parts.extend(front.tokenize(piece))
        word = piece.lstrip()
        if word in targets:
            if word in spans:
                raise ValueError('ambiguous name or predicate')
            spans[word] = slice(start, len(parts))
    if parts != ids:
        raise ArithmeticError('word alignment disagrees with sentence tokenization')
    if len(spans) != 4:
        raise ValueError('missing name or predicate')
    return ids, [spans[w] for w in names], spans[verb]


def _pool(states, size, spans):
    if states.shape != (size, 2048) or not np.isfinite(states).all():
        raise ArithmeticError('invalid R2 token states')
    rows = []
    for span in spans:
        name = states[span].mean(axis=0)
        following = states[span.stop] if span.stop < size else name
        rows.append(np.concatenate((name, following)))
    return np.stack(rows)


class _Features:
    def __init__(self, front):
        self._front = front
        self.stats = dict(calls=0, tokens=0, split_names=0, split_verbs=0, routed_macs=0)

    def _request(self, text, names, verb):
        if self._front is None:
            raise RuntimeError('closed feature session')
        return _align(self._front, text, names, verb)

    def inputs(self, text, names, verb):
        """Unmixed embeddings under the identical pooling rule, with no block execution."""
        ids, spans, _ = self._request(text, names, verb)
        return _pool(self._front.embeddings(ids), len(ids), spans)

    def __call__(self, text, names, verb):
        """Return (3, 4096) in caller order. No routing across requests or PLE."""
        ids, spans, predicate = self._request(text, names, verb)
        x = self._front.start(ids)
        _, output, trace = self._front.block(x[None], 0, augmented=False)
        result = _pool(self._front.read(output)[0], len(ids), spans)
        self.stats['calls'] += 1
        self.stats['tokens'] += len(ids)
        self.stats['split_names'] += sum(s.stop-s.start > 1 for s in spans)
        self.stats['split_verbs'] += int(predicate.stop-predicate.start > 1)
        self.stats['routed_macs'] += int(trace.macs)
        return result


@contextmanager
def features(root):
    """Use front11cy.export(..., root, depth=1) and the existing DB package pins."""
    session = _Features(Front(root, dict(depth=1, front=FRONT, mlps=[dict(pin=MLP)])))
    try:
        yield session
    finally:
        session._front = None
