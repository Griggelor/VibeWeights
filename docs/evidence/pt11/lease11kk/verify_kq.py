"""Recompute KQ, including donor projections, directly from the verified KK matrices."""
from hashlib import sha256
from math import isqrt, sqrt
from pathlib import Path
from random import Random
import runpy
import sys

import numpy as np


KL = runpy.run_path(str(Path(__file__).with_name('verify_kl.py')))
JY, wire = KL['JY'], KL['wire']
fit, dot = JY['fit'], JY['dot']
SCALE = 32768


def nearest(numerator, squared_divisor):
    """Round numerator / sqrt(squared_divisor) exactly, including ties to even."""
    square = numerator * numerator
    low = isqrt(square // squared_divisor)
    margin = 4*square - (2*low+1)**2 * squared_divisor
    high = margin > 0 or (margin == 0 and low % 2 == 1)
    return (low + high) * (-1 if numerator < 0 else 1)


def normalize(rows, original):
    """Python integer norms avoid overflow when several large directions agree."""
    result = original.copy()
    for i, row in enumerate(rows):
        if not row.any():
            continue
        norm2 = sum(v*v for v in row.tolist())
        values = row.astype(float) * SCALE / sqrt(norm2)
        rounded = np.rint(values).astype(np.int64)
        # Re-evaluate the half-integer boundary without floating point.
        for j in np.flatnonzero(abs(values-rounded) >= .5-1e-8):
            rounded[j] = nearest(int(row[j])*SCALE, norm2)
        result[i] = rounded
    return result


def controls(own, offered):
    scores = dot(own, offered)
    full = JY['JZ']['JS']['optimum'](scores)
    mutual = []
    for i, row in enumerate(scores):
        j = int(row.argmax())
        wins = (row >= row[j]).sum() == 1 and (scores[:, j] >= row[j]).sum() == 1
        mutual.append(j if wins else -1)
    for name, mapping in [('mutual', mutual), ('full', full)]:
        rows = np.zeros_like(own)
        for i, j in enumerate(mapping):
            if j >= 0:
                rows[i] = 2*own[i] + offered[j]
        yield name, normalize(rows, own), []


def weights(responses):
    """Integer contrasts and variance numerators, one incoming direction."""
    sizes = [len(row) for row in responses]
    c, n = len(sizes), sizes[0]
    totals = [sum(row) for row in responses]
    center = sum(totals)
    contrasts = [c*s-center for s in totals]
    power = sum(v*v for v in contrasts)
    empty = [0]*c
    if n < 2 or not power:
        return empty, empty, empty, empty
    # S = power / (c*n)^2. The within-class unbiased variance has
    # denominator n*(n-1). Cancel common denominators before division.
    scatter = sum(n*sum(x*x for x in row)-s*s for row, s in zip(responses, totals, strict=True))
    denom = power*(n-1)
    left = max(0, denom - c*(c-1)*scatter)
    def quantize(a, b):
        return [nearest(v*SCALE*a, power*b*b) for v in contrasts]
    project = quantize(left, denom)
    single = empty.copy()
    best = max(contrasts)
    if best > 0 and contrasts.count(best) == 1:
        j = contrasts.index(best)
        single[j] = project[j]
    return project, quantize(1, 1), quantize(left, 2*denom), single


def projections(samples, own, offered):
    excluded = {r.astype('<i4').tobytes() for r in own}
    available = {r.astype('<i4').tobytes(): r for r in offered if r.any()}
    rows = [available[key] for key in sorted(available.keys() - excluded)]
    bank = np.asarray(rows, dtype=np.int64).reshape(-1, own.shape[1])
    c, n, width = samples.shape
    methods = ('project', 'raw', 'weaker', 'single')
    if not len(bank):
        for method in methods:
            yield method, own.copy(), []
        return
    responses = dot(bank, samples.reshape(-1, width)).reshape(-1, c, n)
    directions = [weights(block.tolist()) for block in responses]
    for index, method in enumerate(methods):
        matrix = np.asarray([row[index] for row in directions], dtype=np.int64)
        addition = matrix.T @ bank
        total = SCALE*own + addition
        total[~addition.any(axis=1)] = 0  # keep the exact local row
        yield method, normalize(total, own), np.count_nonzero(matrix, axis=1).tolist()


def stage(samples, banks, questions, reference):
    own = fit(samples)
    if JY['digest'](own) != reference['own'][0]:
        raise ValueError('KQ local head differs from KL')
    table = {}
    for mode, bank in banks.items():
        if JY['digest'](bank) != reference['cases'][mode]['revision']:
            raise ValueError('KQ donor differs from KL')
        records = {}
        for group in (controls(own, bank), projections(samples, own, bank)):
            for name, head, degrees in group:
                answers = dot(questions, head).argmax(axis=1).tolist()
                records[name] = [JY['digest'](head), answers, degrees]
        table[mode] = records
    return table


def expected(folder):
    root = Path(folder)
    source = (root/'kl.json').read_bytes()
    signature, training, exams = KL['inputs'](root)
    # Verify the linked KL record in full, even if the caller did not run KL first.
    prior = list(KL['schools'](training, exams, KL['frozen_model']()))
    KL['verify'](source, dict(schema='vw-window-1', published=0, data=signature,
                              fit=KL['FIT'], schools=prior))
    schools = []
    for ref in prior:
        seed, side = ref['seed'], ref['side']
        slot = seed - 28100
        rows = [group[Random(f'kl-{seed}-{k}').sample(range(36), 36)]
                for k, group in enumerate(training[slot])]
        selected = np.stack(rows)
        order = Random(f'kl-offer-{seed}-{side}').sample(range(8), 8)
        native = fit(selected[side::2, :10])[order]
        other = fit(selected[1-side::2, :10])[order]
        banks = dict(all=native, half=np.vstack((native[:4], other[4:])), none=other)
        stream = selected[side::2, 10:]
        stages = []
        for t, previous in enumerate(ref['stages']):
            known = 2*(t+1)
            parts = []
            if t in (0, 12):
                parts.append(exams[slot, side::2].reshape(-1, 2048))
            if t < 12:
                parts.append(stream[:, known:known+2].reshape(-1, 2048))
            stages.append(stage(stream[:, :known], banks, np.vstack(parts), previous))
        schools.append(dict(seed=seed, side=side, stages=stages))
    return dict(schema='vw-projection-1', published=0, kl=sha256(source).hexdigest(),
                schools=schools)


def verify(raw, result):
    if raw != wire(result) + b'\n':
        raise ValueError('KQ lineage, head, answers or direction counts differ')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: verify_kq.py RECORD DIRECTORY')
    verify(Path(sys.argv[1]).read_bytes(), expected(sys.argv[2]))
    print('PT11KQ OK: 16 schools/sides, 208 stages, 624 offers, 3744 heads')
