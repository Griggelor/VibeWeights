"""Portable endpoint for JR packets and canonical JN01 all-pairs votes."""
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

if __name__ == '__main__':
    # Isolated worker directory contains only these three modules and exam.npy.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import portable11jg as wire
    import compact11jn as compact
else:
    from . import portable11jg as wire, compact11jn as compact

PAIRS = tuple(combinations(range(10), 2))
TASKS = tuple((a, 1 << b) for a, b in PAIRS)


def unpack(packet):
    d, duties, bank = wire.decode(packet, b'JG1D')
    if not set(duties).issubset(TASKS):
        raise ValueError('canonical oriented pairs required')
    return d, duties, bank


def all_pairs(packet):
    _, tasks, bank = unpack(packet)
    if len(tasks) != 45:
        raise ValueError('incomplete vote')
    return bank[[10+tasks.index(t) for t in TASKS]]


def duel(packet, images):
    """Four ranks, then winner and number of actual contests for widths 2,3,4."""
    d, duties, weights = unpack(packet)
    x = wire.pixels(images)
    if x.shape[1] != d:
        raise ValueError('wrong image dimensions')
    values = x.astype(float) @ weights[:, :-1].T + weights[:, -1]
    ranks = np.argsort(-values[:, :10], axis=1, kind='stable')[:, :4]
    index = np.full((10, 10), -1)
    for k, (a, mask) in enumerate(duties, 10):
        b = mask.bit_length()-1
        index[a, b] = index[b, a] = k
    best, used = ranks[:, 0].copy(), np.zeros(len(x), int)
    columns = [ranks]
    for challenger in ranks[:, 1:].T:
        row = index[best, challenger]
        active = np.flatnonzero(row >= 0)
        low = np.minimum(best[active], challenger[active])
        high = np.maximum(best[active], challenger[active])
        best[active] = np.where(values[active, row[active]] < 0, high, low)
        used[active] += 1
        columns.append(np.column_stack((best, used)))
    trace = np.column_stack(columns)
    if len(duties) == 45:
        signs = values[:, [10+duties.index(t) for t in TASKS]] < 0
        trace = np.column_stack((trace, signs))
    return trace.astype('u1')


def ballot(packet, images):
    bank = compact.unpack(packet)
    if len(bank) != 45:
        raise ValueError('45 signed rows required')
    signs = compact.direct(images, bank) < 0
    votes = np.zeros((len(images), 10), int)
    for column, (a, b) in zip(signs.T, PAIRS, strict=True):
        votes[:, a] += ~column
        votes[:, b] += column
    return np.column_stack((votes.argmax(1), signs)).astype('u1')


def apply(packet, images):
    return ballot(packet, images) if packet[:4] == b'JN01' else duel(packet, images)


if __name__ == '__main__':
    exam = np.load('exam.npy', allow_pickle=False)
    for _ in range(int(sys.argv[1])):
        n = int.from_bytes(sys.stdin.buffer.read(4), 'little')
        if not 0 < n <= 400000:
            raise ValueError('frame size')
        data = sys.stdin.buffer.read(n)
        if len(data) != n:
            raise ValueError('incomplete frame')
        sys.stdout.buffer.write(apply(data, exam).tobytes())
    if sys.stdin.buffer.read(1) or any(m.startswith('vibeweights') for m in sys.modules):
        raise ValueError('trailing input or project loaded')
