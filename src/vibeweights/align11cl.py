"""Identify the input/output wiring of a frozen CG kernel by active endpoint queries."""
from dataclasses import dataclass
from hashlib import sha256
from itertools import permutations, product

import numpy as np

from . import core11cg as cg

QUERIES = tuple((start, ops) for length in (2, 3, 4)
                for start in range(4) for ops in product(range(2), repeat=length))
MAPS = tuple(product(permutations(range(4)), permutations(range(2))))


def observe_steps(core):
    state, command = np.indices((4, 2)).reshape(2, -1)
    return cg.transition(core, state, command).reshape(4, 2)


def conjugates(transitions):
    """Each candidate maps the recipient alphabet to that of the source."""
    if (transitions.shape != (4, 2) or transitions.dtype.kind not in 'iu'
            or transitions.min() < 0 or transitions.max() > 3):
        raise ValueError('invalid transition map')
    return np.stack([np.argsort(p)[transitions[np.ix_(p, q)]] for p, q in MAPS])


def endpoints(tables, start, ops):
    state = np.full(len(tables), start, dtype=int)
    indices = np.arange(len(tables))
    for op in ops:
        state = tables[indices, state, op]
    return state


def prepare(tables):
    if (tables.shape != (len(MAPS), 4, 2) or tables.dtype.kind not in 'iu'
            or tables.min() < 0 or tables.max() > 3):
        raise ValueError('invalid library')
    return np.stack([endpoints(tables, *question) for question in QUERIES], axis=1)


@dataclass(frozen=True)
class Fit:
    matches: tuple
    log: tuple

    @property
    def choice(self):
        return self.matches[0] if len(self.matches) == 1 else None


def calibrate(predictions, query, *, rng=None, budget=4):
    """Query returns one end state. No access to internal steps, labels or exam cases."""
    if (predictions.shape != (len(MAPS), len(QUERIES)) or predictions.dtype.kind not in 'iu'
            or predictions.min() < 0 or predictions.max() > 3
            or type(budget) is not int or not 1 <= budget <= len(QUERIES)):
        raise ValueError('invalid search inputs')
    remaining = np.arange(len(MAPS))
    free = np.ones(len(QUERIES), dtype=bool)
    history = []
    for _ in range(budget):
        if len(remaining) < 2:
            break
        options = np.flatnonzero(free)
        if rng is None:
            current = predictions[remaining]
            cost = sum((current == v).sum(axis=0)**2 for v in range(4))
            idx = int(options[cost[options].argmin()])
            if cost[idx] == len(remaining)**2:
                break
        else:
            idx = int(rng.choice(options))
        free[idx] = False
        value = query(*QUERIES[idx])
        if type(value) is not int or value not in range(4):
            raise ValueError('invalid end state')
        remaining = remaining[predictions[remaining, idx] == value]
        history.append((idx, value, len(remaining)))
    return Fit(tuple(map(int, remaining)), tuple(history))


def read_kernel(kernel, source, expected):
    if sha256(kernel).hexdigest() != expected:
        raise ValueError('unexpected kernel')
    return cg._read(kernel, cg.KERNEL, cg.CORE, source)


def transplant(kernel, source, expected, log):
    """Replay the active transcript with the pinned kernel. Return weights, no dispatch table."""
    a, b, w, d = read_kernel(kernel, source, expected)
    readings = iter(log)

    def answer(start, ops):
        try:
            index, value, _ = next(readings)
        except StopIteration as err:
            raise ValueError('incomplete transcript') from err
        if type(index) is not int or index not in range(len(QUERIES)) or QUERIES[index] != (start, ops):
            raise ValueError('unexpected question')
        return value

    predicted = prepare(conjugates(observe_steps((a, b, w, d))))
    fit = calibrate(predicted, answer)
    if fit.choice is None or fit.log != log or any(type(n) is not int for _, _, n in log):
        raise ValueError('inconclusive or inconsistent transcript')
    pos, cmd = MAPS[fit.choice]
    aligned = (a[[*pos, 4+cmd[0], 4+cmd[1]]], b, w[:, pos], d[list(pos)])
    return cg._seal(cg.KERNEL, source, cg.weights(aligned, cg.CORE))
