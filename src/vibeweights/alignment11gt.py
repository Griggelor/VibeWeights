"""Identify a common signed axis permutation from paid, unlabelled probes."""
from dataclasses import dataclass, replace
from math import prod

from . import fused11gm as gm
from .probe11gp import Workshop
from .specialists11gh import vector


@dataclass(frozen=True, slots=True)
class Frame:
    # Each sender coordinate names a signed, one-based local axis.
    axes: tuple

    def __post_init__(self):
        if sorted(map(abs, vector(self.axes))) != list(range(1, len(self.axes)+1)):
            raise ValueError('not a signed permutation')

    def forward(self, row):
        vector(row, len(self.axes))
        return tuple((1 if j > 0 else -1)*row[abs(j)-1] for j in self.axes)

    def back(self, row):
        vector(row, len(self.axes))
        output = [0]*len(row)
        for j, x in zip(self.axes, row, strict=True):
            output[abs(j)-1] = x if j > 0 else -x
        return tuple(output)

    def receive(self, packet, expected):
        head = gm.Head.restore(packet, expected)
        return gm.Head.build({w: self.back(v) for w, v in head.weights}).pack()


def questions(width):
    """Probe each coordinate with its binary index and protect the parity."""
    if type(width) is not int or width < 1:
        raise ValueError('unknown width')
    rows = [(2,)*width]
    for bit in range((width-1).bit_length()):
        rows.append(tuple(2 if i & (1 << bit) else -2 for i in range(width)))
    # An even number of measurements preserves each column's parity under inversion.
    if len(rows) % 2 == 0:
        rows.append((2,)*width)
    rows.append(tuple(2*prod(x//2 for x in col) for col in zip(*rows, strict=True)))
    return tuple(rows)


def infer(pairs):
    """Accept only a unique exact signed matching. Ambiguity is a paid failure."""
    if (type(pairs) is not tuple or not pairs
            or any(type(p) is not tuple or len(p) != 2 for p in pairs)):
        raise ValueError('missing probe input or return')
    n = len(vector(pairs[0][0]))
    for pair in pairs:
        for row in pair:
            if any(abs(x) != 2 for x in vector(row, n)):
                raise ValueError('unknown probe value')
    probes, answers = zip(*pairs, strict=True)
    reference = {}
    for j, col in enumerate(zip(*probes, strict=True), 1):
        if col in reference:
            return None
        reference[col] = j
        reference[tuple(-x for x in col)] = -j
    chosen = tuple(reference.get(col, 0) for col in zip(*answers, strict=True))
    if 0 in chosen or len(set(map(abs, chosen))) != n:
        return None
    return Frame(chosen)


def hybrid(state):
    if type(state) is not Workshop or state.mode != 'uniform':
        raise ValueError('expected an equal-weight purchase ledger')
    simple = dict(state.head().weights)
    weighted = dict(replace(state, mode='gh').head().weights)
    return gm.Head.build({w: (simple if n <= 2 else weighted)[w] for w, n in state.counts})
