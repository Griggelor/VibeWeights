"""Warm LC inference benchmark. Compare the same packets, images and answers."""
import json
import os
from pathlib import Path
import platform
import sys
from time import perf_counter_ns
import tracemalloc

import numpy as np

import images11lc as lc


ARCHIVE = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/peer11kx'
PINS = {'fashion': 'bb4f5b190457acac2af357ab1935288a7a09d7549a58f82660339779d9783b43',
        'kmnist': 'dadc2ed919555099ef64f5f3b0716c3de5cdc8784d1ff85c3df42fde1792cb29'}
ROUNDS = 8
BATCHES = (1, 32, 1000)
STAGES = ('local', 'first', 'left', 'right')


def _margins(images, rows, indices, tasks):
    """One selected row per image. All sums are exact within the JG pixel bounds."""
    selected = rows[tasks]
    return np.einsum('ij,ij->i', images[indices], selected[:, :-1]) + selected[:, -1]


def consent(packet, images, *, selective):
    own, tasks, banks, _, _ = lc.kp.ke.decode(packet)
    x = lc.wire.pixels(images)
    if len(banks) != 2 or np.array_equal(*banks) or x.shape[1]+1 != own.shape[1]:
        raise ValueError('LF requires two separate compatible banks')
    lookup = np.full((10, 10), -1, dtype=np.intp)
    for j, (a, bits) in enumerate(tasks):
        b = bits.bit_length()-1
        lookup[a, b] = lookup[b, a] = j

    # JG bounds every product sum, including the intercept, below 2**50.
    weights = own if selective else np.vstack([own, *banks])
    scores = x.astype(float) @ weights[:, :-1].astype(float).T + weights[:, -1]
    first, second, third = np.argsort(-scores[:, :10], axis=1, kind='stable')[:, :3].T
    best = first.copy()
    row = lookup[first, second]
    paid = np.flatnonzero(row >= 0)
    ids = row[paid]
    if selective:
        total = _margins(x, banks[0], paid, ids) + _margins(x, banks[1], paid, ids)
    else:
        total = scores[paid, 10+ids] + scores[paid, 20+ids]
    switch = (total < 0) != (second[paid] < first[paid])
    best[paid[switch]] = second[paid[switch]]

    row = lookup[best, third]
    left = np.flatnonzero(row >= 0)
    if selective:
        vote = _margins(x, banks[0], left, row[left])
        right = left[(vote < 0) != (third[left] < best[left])]
        vote = _margins(x, banks[1], right, row[right])
        change = right[(vote < 0) != (third[right] < best[right])]
        work = (10*len(x), 2*len(paid), len(left), len(right))
    else:
        reverse = third[left] < best[left]
        a = (scores[left, 10+row[left]] < 0) != reverse
        b = (scores[left, 20+row[left]] < 0) != reverse
        change = left[a & b]
        work = (scores.size,)
    best[change] = third[change]
    return best.astype('u1'), work


def original(packet, images):
    return lc.kp.ke.apply(packet, images)[:, 7], (30*len(images),)


def scalar(packet, images):
    labels, work = lc.selective(packet, images)
    return labels, tuple(work[k] for k in STAGES)


def dense(packet, images):
    return consent(packet, images, selective=False)


def grouped(packet, images):
    return consent(packet, images, selective=True)


METHODS = dict(ke=original, dense=dense, scalar=scalar, grouped=grouped)


def restore(seed, block, record):
    """Refit the LC consent head from the same unlabelled exam split."""
    def part(start, end):
        return block[:, start:end].reshape(-1, 196), np.repeat(np.arange(10), end-start)

    _, confusion = lc.jg.observe(part(48, 51), part(51, 71))
    tasks = lc.jr.rankings(seed, confusion)['ranked'][:10]
    query = lc.wire.encode(b'JG1Q', 196, tasks)
    offers = tuple(lc.jg.teach(query, group) for group in (block[:, :24], block[:, 24:48]))
    packet = lc.kp.ke.encode(lc.jg.local(*part(48, 95)), offers, (0, 0))
    if (record['seed'] != seed or list(map(lc.stamp, (query, *offers))) != record['packets']
            or lc.stamp(packet) != record['heads'][2] or len(packet) != record['sizes'][2]):
        raise ValueError('LF purchase or head differs from LC')
    images, truth = part(95, 195)
    reference = original(packet, images)[0]
    if int((reference == truth).sum()) != record['arms']['agree'][0]:
        raise ValueError('LF reference differs from LC')
    return packet, images, reference, tuple(record['selective'][k] for k in STAGES)


def sources(folder):
    name, x, y, _, _ = lc.panels11ji.inputs(folder)
    raw = (ARCHIVE/f'lc_{name}.json').read_bytes()
    if lc.stamp(raw) != PINS[name]:
        raise ValueError('LF requires the pinned LC archive')
    ref = json.loads(raw)
    sizes, indices = lc.reserve(name, y)
    blocks = x[indices]
    if (sizes != ref['available'] or lc.stamp(indices.astype('<i4').tobytes()) != ref['split']
            or lc.stamp(blocks[:, :, 95:].tobytes()) != ref['exam']):
        raise ValueError('LF images differ from LC')
    schools = [restore(lc.START[name]+i, block, record)
               for i, (block, record) in enumerate(zip(blocks, ref['schools'], strict=True))]
    return name, schools


def check(y, expected):
    if y.dtype != np.uint8 or not np.array_equal(y, expected):
        raise ArithmeticError('LF changed an answer')


def measure(method, school, width):
    packet, x, expected, target = school
    total, rows = 0, []
    for pos in range(0, len(x), width):
        batch = x[pos:pos+width]
        start = perf_counter_ns()
        y, work = method(packet, batch)
        total += perf_counter_ns() - start
        check(y, expected[pos:pos+width])
        rows.append(work)
    counts = tuple(map(sum, zip(*rows, strict=True)))
    if counts != (target if method in (scalar, grouped) else (30*len(x),)):
        raise ArithmeticError('LF different number of rows evaluated')
    return total


def peak(method, school, width):
    packet, x, expected, _ = school
    batch = x[:width]
    tracemalloc.start()
    try:
        start = tracemalloc.get_traced_memory()[0]
        y, _ = method(packet, batch)
        maximum = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    check(y, expected[:width])
    return maximum-start


def benchmark(schools, width):
    ns = {key: [0]*ROUNDS for key in METHODS}
    keys = list(METHODS)
    for r in range(-1, ROUNDS):
        for i, school in enumerate(schools):
            start = (r+i) % len(keys)
            for key in keys[start:] + keys[:start]:
                elapsed = measure(METHODS[key], school, width)
                if r >= 0:
                    ns[key][r] += elapsed
    result = {}
    for key, times in ns.items():
        lo, median, hi = np.percentile(times, [25, 50, 75]).tolist()
        memory = max(peak(METHODS[key], school, width) for school in schools)
        result[key] = dict(ns=times, q1_ns=lo, median_ns=median, q3_ns=hi,
                           peak_bytes=memory, grouped_faster=sum(a < b for a, b in
                                                               zip(ns['grouped'], times, strict=True)))
    return dict(batch=width, calls=sum((len(s[1])+width-1)//width for s in schools), results=result)


def run(folder):
    name, schools = sources(folder)
    costs = dict(zip(STAGES, map(sum, zip(*(s[3] for s in schools), strict=True)), strict=True))
    return dict(schema='vw-timing-1', published=0, name=name, numpy=np.__version__,
                python=platform.python_version(), machine=platform.machine(),
                threads={k: os.getenv(k) for k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS')},
                packet_bytes=len(schools[0][0]), dense_dots=30*sum(len(s[1]) for s in schools),
                selective=costs, warmup=1, rounds=ROUNDS,
                measurements=[benchmark(schools, width) for width in BATCHES])


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: timing11lf.py IMAGE_DIRECTORY')
    print(json.dumps(run(sys.argv[1]), sort_keys=True, separators=(',', ':'), allow_nan=False))
