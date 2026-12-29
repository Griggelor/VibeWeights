"""Private sender coordinates, selective remeasurement and many-to-many reuse.

The host owns the sensor and pays on each invocation, including failed probes.
A missing channel returns zero throughout the survey. An initial live channel
can suffer one sign error. Follow-up readings must be clean.
"""
from collections import Counter
from dataclasses import dataclass, replace

from . import alignment11gt as gt
from .fused11gm import Head
from .probe11gp import Workshop
from .specialists11gh import dot, observation, vector


@dataclass(frozen=True, slots=True)
class Coordinates:
    """Map each sender column to a signed one-based receiver axis, or abstain."""
    axes: tuple

    def __post_init__(self):
        known = [abs(a) for a in vector(self.axes) if a]
        if len(known) != len(set(known)) or any(a > len(self.axes) for a in known):
            raise ValueError('incompatible partial frame')

    def receive(self, packet, expected):
        head = Head.restore(packet, expected)
        if not any(self.axes):
            raise ValueError('no measured correspondence')
        result = {}
        for w, values in head.weights:
            row = [0]*len(self.axes)
            for axis, value in zip(self.axes, values, strict=True):
                if axis:
                    row[abs(axis)-1] = value if axis > 0 else -value
            result[w] = tuple(row)
        return Head.build(result).pack()


def _reading(x, axis):
    return (x[axis-1] if axis > 0 else -x[-axis-1]) if axis else 0


def _divide(size, candidates):
    # At Hamming distance one the two signs of one axis can both fit
    # only in the two-question case. Opposite signs split automatically.
    order = sorted(set(map(abs, candidates)))
    positive = set(order[:len(order)//2])
    return tuple((2 if abs(a) in positive else -2)*(1 if a > 0 else -1)
                 for a in (next((c for c in candidates if abs(c) == j), j)
                           for j in range(1, size+1)))


def measure(width, sensor, repair='omit'):
    """Infer an independent GT frame. Return uncertain channels as zeros.

    For a parity failure remove axes already identified, then bisect the
    remaining signed candidates. Even a single candidate must be confirmed.
    """
    if repair not in ('omit', 'repeat', 'adaptive'):
        raise ValueError('unknown repair')
    probes = gt.questions(width)

    def read(q):
        y = vector(sensor(q), width)
        if any(v not in (-2, 0, 2) for v in y):
            raise ValueError('unknown sensor value')
        return y

    pairs = tuple((q, read(q)) for q in probes)
    if all(all(y) for _, y in pairs):
        frame = gt.infer(pairs)
        if frame is not None:
            return Coordinates(frame.axes)
    signatures = {tuple(_reading(q, a) for q in probes): a
                  for j in range(1, width+1) for a in (j, -j)}
    columns = tuple(zip(*(y for _, y in pairs), strict=True))
    ids = [signatures.get(col, 0) for col in columns]
    counts = Counter(map(abs, ids))
    axes = tuple(a if counts[abs(a)] == 1 else 0 for a in ids)
    result = Coordinates(axes)
    uncertain = [i for i, a in enumerate(axes) if not a and any(columns[i])]
    if repair == 'omit' or len(uncertain) != 1:
        return result
    index, = uncertain
    column = columns[index]
    if not all(column):
        return result
    candidates = [axis for code, axis in signatures.items() if not counts[abs(axis)]
                  and sum(x != y for x, y in zip(code, column, strict=True)) == 1]
    if not candidates:
        return result
    for fixed in probes:
        question = fixed if repair == 'repeat' else _divide(width, candidates)
        reply = read(question)
        if any(v != _reading(question, a) for j, (v, a) in
               enumerate(zip(reply, axes, strict=True)) if j != index):
            return result
        candidates = [a for a in candidates if _reading(question, a) == reply[index]]
        if not candidates or (repair == 'adaptive' and len(candidates) == 1):
            break
    if len(candidates) != 1:
        return result
    return Coordinates(axes[:index]+tuple(candidates)+axes[index+1:])


def evidence(state, lessons):
    """Observe the bought rows on the receiver's current paid examples."""
    if type(state) is not Workshop or state.mode != 'uniform':
        raise ValueError('expected paid uniform workshop')
    groups = {w: [] for w, _ in state.local.weights}
    for record in lessons:
        word, x, y = observation(record)
        if word not in groups or y not in (-1, 1):
            raise ValueError('invalid own example')
        vector(x, len(dict(state.local.weights)[word]))
        groups[word].append((x, y))
    if any(len(groups[w]) > n for w, n in state.counts):
        raise ValueError('unpaid observations')
    return {(s, w): tuple((dot(x, v) < 0) == (y < 0) for x, y in groups[w])
            for s, w, _, _, v in state.deliveries}


def supported(state, lessons):
    """Propose any number of rows per activity and activities per sender."""
    return tuple(key for key, hits in evidence(state, lessons).items()
                 if 2*sum(hits) > len(hits))


def view(state, keys):
    """An ephemeral GP2 input. Keep the paid original for later reassessment."""
    active = {r[:2] for r in state.deliveries}
    if type(keys) is not tuple or len(set(keys)) != len(keys) or not active.issuperset(keys):
        raise ValueError('unknown or duplicate selection')
    return replace(state, deliveries=tuple(r for r in state.deliveries if r[:2] in keys),
                   retired=tuple(sorted(set(state.retired) | (active - set(keys)))))


def withdraw(state, source, word=None):
    """Remove a purchased row or all rows of a sender before reselection."""
    keys = [r[:2] for r in state.deliveries
            if r[0] == source and (word is None or r[1] == word)]
    if not keys:
        raise ValueError('missing active delivery')
    for key in keys:
        state = state.withdraw(*key)
    return state
