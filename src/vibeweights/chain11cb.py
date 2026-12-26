"""One-operation neural and empirical predictors. Neither knows the task permutations."""
from dataclasses import dataclass

import numpy as np

from .campus11au import Learner

OBJECTS = 48
STATES = 4
OPCODES = 2
WIDTH = OBJECTS + STATES + OPCODES


def _indices(values, limit, low=0):
    a = np.asarray(values)
    if a.dtype.kind not in 'iu' or not a.size or np.any(a < low) or np.any(a >= limit):
        raise ValueError('invalid symbol')
    return a


def _rows(indices):
    a = _indices(indices, OBJECTS)
    if a.ndim != 1 or len(np.unique(a)) != len(a):
        raise ValueError('invalid object rows')
    return a


def encode(ids, given, op):
    ids, given, op = _indices(ids, OBJECTS, -1), _indices(given, STATES, -1), _indices(op, OPCODES)
    if (ids.ndim != 1 or ids.shape != given.shape or ids.shape != op.shape
            or np.any((ids < 0) & (given < 0))):
        raise ValueError('ambiguous one-step input')
    x = np.zeros((len(ids), WIDTH))
    rows = np.arange(len(ids))
    for block, offset in ((ids, 0), (given, OBJECTS), (op, OBJECTS+STATES)):
        use = block >= 0
        x[rows[use], offset + block[use].astype(int)] = 1.
    return x


def train(lessons, seed, *, start=None, subset=None):
    """Use a fresh Adam state. Restrict changes to designated rows if requested."""
    ids, given, op, labels = lessons
    x = encode(ids, given, op)
    y = _indices(labels, STATES)
    if y.shape != (len(x),) or len(x) % 32:
        raise ValueError('incomplete training batch')
    model = Learner(WIDTH, STATES, seed, 64)
    if start is not None:
        model.w = [p.copy() for p in start]
    if subset is not None:
        rows = _rows(subset)
        if start is None or not np.array_equal(np.unique(ids), np.sort(rows)):
            raise ValueError('wrong training membership')
        # Adam moments are elementwise. With no cross-parameter terms, dropping
        # a frozen coordinate's update is equivalent to masking its gradient.
        frozen = np.ones(WIDTH, dtype=bool)
        frozen[rows] = False
    rng = np.random.default_rng(seed+100000)
    for _ in range(80):
        for batch in rng.permutation(len(x)).reshape(-1, 32):
            model.learn(x[batch], y[batch])
            if subset is not None:
                model.w[0][frozen] = start[0][frozen]
                for param, fixed in zip(model.w[1:], start[1:], strict=True):
                    param[:] = fixed
    return tuple(model.w)


def packet(parent, branch, ids):
    """Only for this controlled common parent. No general-purpose import format."""
    rows = _rows(ids)
    if any(u.shape != v.shape or u.dtype != v.dtype or not np.isfinite(v).all()
           for u, v in zip(parent, branch, strict=True)):
        raise ValueError('invalid branch')
    frozen = np.ones(WIDTH, dtype=bool)
    frozen[rows] = False
    if (branch[0][frozen].tobytes() != parent[0][frozen].tobytes()
            or any(a.tobytes() != b.tobytes() for a, b in zip(parent[1:], branch[1:], strict=True))):
        raise ValueError('shared weights changed')
    return rows.astype(np.uint8), branch[0][rows].copy()


def apply(parent, *parts):
    result = tuple(p.copy() for p in parent)
    used = set()
    for ids, values in parts:
        rows = _rows(ids)
        if (used.intersection(rows) or values.shape != (len(rows), result[0].shape[1])
                or values.dtype != result[0].dtype or not np.isfinite(values).all()):
            raise ValueError('incompatible object update')
        used.update(rows)
        result[0][rows] = values
    return result


@dataclass
class Table:
    named: np.ndarray
    explicit: np.ndarray

    @classmethod
    def from_lessons(cls, *blocks):
        named = np.full((OBJECTS, OPCODES), -1, np.int8)
        explicit = np.full((STATES, OPCODES), -1, np.int8)
        for block in blocks:
            # Distinct later lessons can supersede an earlier object fact.
            revised = {}
            for obj, given, op, value in zip(*block, strict=True):
                if given < 0:
                    if revised.setdefault((obj, op), value) != value:
                        raise ValueError('conflicting object observations')
                    named[obj, op] = value
                else:
                    if explicit[given, op] not in (-1, value):
                        raise ValueError('conflicting transition')
                    explicit[given, op] = value
        if np.any(named < 0) or np.any(explicit < 0):
            raise ValueError('incomplete table')
        return cls(named, explicit)

    def step(self, ids, given, op):
        return np.where(given >= 0, self.explicit[given, op], self.named[ids, op])


@dataclass
class Network:
    weights: tuple

    def step(self, ids, given, op):
        a, b, w, d = self.weights
        h = np.tanh(encode(ids, given, op) @ a + b)
        return (h @ w + d).argmax(1)


def run(reader, ids, given, commands):
    """Execute the same fixed controller for both predictors without teacher forcing."""
    commands = _indices(commands, OPCODES)
    ids, given = _indices(ids, OBJECTS), _indices(given, STATES, -1)
    if commands.ndim != 2 or ids.shape != (len(commands),) or given.shape != ids.shape:
        raise ValueError('incompatible chain inputs')
    first = state = reader.step(ids, given, commands[:, 0])
    anonymous = np.full(len(ids), -1, int)
    for op in commands[:, 1:].T:
        state = reader.step(anonymous, state, op)
    return first, state
