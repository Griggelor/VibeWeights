"""Derive separating probes from the imported predictor. No reference transitions."""
from dataclasses import dataclass
from hashlib import sha256
from itertools import product

import numpy as np

from . import core11cg as cg

ASSIGNMENTS = np.array(list(product(range(2), repeat=2)))


@dataclass(frozen=True)
class Experiment:
    vehicle: int
    pattern: tuple
    predicted: tuple
    tried: int


def _integers(data):
    # Reject mixed Python containers before NumPy can silently coerce True to 1.
    if not isinstance(data, np.ndarray):
        if any(isinstance(v, (bool, np.bool_)) or not isinstance(v, (int, np.integer))
               for v in np.asarray(data, dtype=object).flat):
            raise ValueError('integer measurements required')
    result = np.asarray(data)
    if result.dtype.kind not in 'iu':
        raise ValueError('integer array required')
    return result


def search(positions, core, *, paired=True, budget=256):
    """Shortest separating sequence, with the work budget chosen by the caller."""
    positions = _integers(positions)
    if (type(paired) is not bool or positions.ndim != 1 or not positions.size
            or positions.min() < 0 or positions.max() > 3):
        raise ValueError('invalid positions or search mode')
    if type(budget) is not int or budget < 1:
        raise ValueError('positive search budget required')
    trials = 0
    size = 2 if paired else 1
    options = ASSIGNMENTS if paired else np.array([[0], [1]])
    length = 1
    # In single mode a longer sequence is also allowed if a one-step probe fails.
    while trials < budget:
        for pattern in product(range(size), repeat=length):
            if len(set(pattern)) != size:
                continue
            for start in np.unique(positions):
                trials += 1
                state = np.full(len(options), start, dtype=int)
                for col in pattern:
                    state = cg.transition(core, state, options[:, col])
                if len(set(state)) == len(options):
                    vehicle = int(np.flatnonzero(positions == start)[0])
                    return Experiment(vehicle, pattern, tuple(map(int, state)), trials)
                if trials >= budget:
                    return None
        length += 1


def schedule(probe, order):
    """One covering matching, then a cyclic shift by one to break all previous pairs."""
    order = _integers(order)
    if order.dtype.kind not in 'iu' or not np.array_equal(np.sort(order, axis=None), np.arange(32)):
        raise ValueError('32 distinct switch identities required')
    if order.shape != (32,):
        raise ValueError('invalid order shape')
    groups = (np.vstack([order.reshape(-1, 2), np.roll(order, -1).reshape(-1, 2)])
              if len(probe.predicted) == 4 else order[:, None])
    return groups, np.full(len(groups), probe.vehicle), groups[:, probe.pattern]


def decode(probe, groups, responses, head):
    """Accept only a unique surviving assignment per group and agreement across rounds.

    A batch of transcripts can be supplied for fault injection. Returned -1 rows
    denote rejection. None as head selects the direct equality control.
    """
    responses = _integers(responses)
    groups = _integers(groups)
    if (responses.ndim != 2 or responses.dtype.kind not in 'iu' or responses.size == 0
            or responses.min() < 0 or responses.max() > 3 or groups.ndim != 2
            or groups.dtype.kind not in 'iu' or groups.shape[1] not in (1, 2)
            or responses.shape[1] != len(groups) or len(groups) not in (16, 32)
            or sorted(groups.ravel().tolist()) != sorted(list(range(32))*(groups.size//32))
            or len(probe.predicted) != 2**groups.shape[1]):
        raise ValueError('invalid response or coverage')
    n = len(responses)
    count = groups.size // 32
    if not count or any(set(row) != set(range(32)) for row in groups.reshape(count, 32)):
        raise ValueError('incomplete matching')
    matches = responses[:, :, None] == probe.predicted
    if head is None:
        keep = matches
    else:
        keep = np.where(matches, head.step(True, True) != -1, head.step(True, False) != -1)
    valid = (keep.sum(axis=2) == 1).all(axis=1)
    options = ASSIGNMENTS if groups.shape[1] == 2 else np.array([[0], [1]])
    inferred = options[keep.argmax(axis=2)].reshape(n, count, 32)
    aligned = np.take_along_axis(inferred, groups.reshape(count, 32).argsort(axis=1)[None], axis=2)
    valid &= (aligned == aligned[:, :1]).all(axis=(1, 2))
    return np.where(valid[:, None], aligned[:, 0], -1)


@dataclass(frozen=True)
class Revision:
    base: str
    updates: tuple


def propose(recipient, source, order, answers, head):
    """Reconstruct both rounds internally. A single matching never authorizes a revision."""
    facts, core = cg.load(recipient, source)
    positions, switches = cg.recall(facts)
    probe = search(positions, core)
    if probe is None:
        return None
    groups, _, _ = schedule(probe, order)
    target, = decode(probe, groups, [answers], head)
    if target[0] == -1:
        return None
    updates = tuple((int(i), int(target[i])) for i in np.flatnonzero(target != switches))
    return Revision(sha256(recipient).hexdigest(), updates)


def rebuild(recipient, source, kernel, kernel_hash, revision, withdraw=()):
    """Apply confirmed edits independently to an immutable base. No live write path."""
    if revision.base != sha256(recipient).hexdigest():
        raise ValueError('stale base')
    updates = dict(revision.updates)
    if (len(updates) != len(revision.updates) or any(type(i) is not int or not 0 <= i < 32 or
            type(v) is not int or v not in (0, 1) for i, v in revision.updates)
            or any(type(i) is not int or i not in updates for i in withdraw)
            or len(set(withdraw)) != len(withdraw)):
        raise ValueError('invalid revision or withdrawal')
    original, core = cg.load(recipient, source)
    positions, switches = cg.recall(original)
    expected = switches.copy()
    new = [a.copy() for a in original]
    for i, v in revision.updates:
        if v == switches[i]:
            raise ValueError('unexpected no-op')
        if i not in withdraw:
            candidates = np.flatnonzero(switches == v)
            if not len(candidates):
                raise ValueError('no learned reference')
            # Always copy the original reference even if it is itself being edited.
            new[0][i+32] = original[0][int(candidates[0])+32]
            expected[i] = v
    result = cg.assimilate(new, kernel, source, kernel_hash)
    restored, after = cg.load(result, source)
    pos, sw = cg.recall(restored)
    if (not np.array_equal(positions, pos) or not np.array_equal(expected, sw)
            or cg.weights(core, cg.CORE) != cg.weights(after, cg.CORE)):
        raise ValueError('unintended revision effects')
    return result
