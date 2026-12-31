"""Reconstruct JN from image panels, JH reference fits and independent bit streams."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy

import numpy as np

HERE = Path(__file__).resolve().parent
J = runpy.run_path(str(HERE.parent/'judge11jc'/'verify_jh.py'))
PAIRS = J['pairs']


def stamp(blob):
    return sha256(blob).hexdigest()


def binary(rows):
    dimension = rows.shape[1]-1
    stream = b'JN01'+bytes([len(rows)])+dimension.to_bytes(2, 'little')
    for row in rows.tolist():
        data, last = row[:-1], row[-1]
        width = next(k for k in range(1, 65)
                     if -(1 << (k-1)) <= min(data) and max(data) < (1 << (k-1)))
        stream += bytes([width])+last.to_bytes(8, 'little', signed=True)
        words = ''.join(format(v % (2**width), f'0{width}b') for v in data[::-1])
        stream += int(words, 2).to_bytes((len(words)+7)//8, 'little')
    return stream + sha256(stream).digest()


def count(negative):
    winners = np.where(negative, np.array(PAIRS)[:, 1], np.array(PAIRS)[:, 0])
    return np.column_stack([(winners == j).sum(1) for j in range(10)])


def summarize(rows, x, truth):
    raw = binary(rows)
    out = dict(gm=len(J['packed'](rows)), packed=len(raw), raw=stamp(raw))
    scores = J['exact'](np.c_[x, np.ones(len(x), dtype=int)], rows.T)
    if len(rows) == 45:
        signs = scores < 0
        scores = count(signs)
        divisors = np.maximum(1, np.gcd.reduce(np.abs(rows[:, :-1]), axis=1))
        reduced = np.floor_divide(rows, divisors[:, None])
        packed = binary(reduced)
        low, high = [], []
        for row in reduced:
            q = 1
            while row[:-1].max() >= 128*q or row[:-1].min() < -128*q:
                q *= 2
            left = row[:-1] - row[:-1] % q
            low.append(x @ left + row[-1])
            high.append(x @ (left+q-1) + row[-1])
        low, high = np.stack(low, 1), np.stack(high, 1)
        rough = low + high < 0
        refine = (low < 0) != (high < 0)
        if np.any((signs != rough) & ~refine):
            raise ArithmeticError('uncertified sign')
        approx = count(rough).argmax(1)
        out.update(reduced=len(packed), head=stamp(packed),
                   paths=stamp(np.stack([signs, rough, refine]).astype('u1').tobytes()),
                   refinements=int(refine.sum()), rough_flips=int(np.count_nonzero(signs != rough)),
                   rough_changes=int(np.count_nonzero(approx != scores.argmax(1))),
                   rough_hit=int(np.count_nonzero(approx == truth)))
    hit, ties, confusion = J['summary'](scores, rows, truth)[:3]
    return dict(out, hit=hit, ties=ties, scores=stamp(scores.astype('<i8').tobytes()),
                errors=[sum(row)-row[i] for i, row in enumerate(confusion)])


def learned(bank, lessons, exam):
    z = np.c_[lessons, np.ones(200, int)] @ bank.T
    totals = z.sum(0)
    design = (200*z-totals).astype(float)/200/1e6
    penalty = np.square(design).sum()/200
    labels = np.repeat(np.eye(10), 20, axis=0)
    dual = np.linalg.solve(design@design.T + penalty*np.eye(200), labels)
    coef = np.rint(1e6*(design.T @ dual).T).astype(np.int64)
    shifted = 200*bank.astype(object)
    shifted[:, -1] -= totals
    result = (coef.astype(object) @ shifted).astype(np.int64)
    live = np.c_[exam, np.ones(len(exam), int)]
    if not np.array_equal(J['exact'](200*(live@bank.T)-totals, coef.T), J['exact'](live, result.T)):
        raise ArithmeticError('folding changed scores')
    return result, stamp(count(z < 0).argmax(1).astype('u1').tobytes())


def school(seed, data, beta):
    x, y, exam, truth = data
    bins = [[] for _ in range(10)]
    for i, label in enumerate(y):
        bins[label].append(i)
    offset = 1000 if len(x) == 60000 else 0
    slots = [Random(f'jh-{seed}-{k}').sample(pool[offset:], 93) for k, pool in enumerate(bins)]
    if len(set(map(bytes, np.vstack([x[slots].reshape(930, -1), exam])))) != 930 + len(exam):
        raise ValueError('duplicate split')
    fresh = x[[i for group in slots for i in group[73:]]]
    choices = list(J['choices'](seed, x, slots, beta))
    for mode in range(4):
        rows = [options[J['ja']['fault'](seed, j, mode)] for j, options in enumerate(choices)]
        votes, revised, base = np.array(rows, dtype=np.int64).transpose(1, 0, 2)[:3]
        stack, forecast = learned(base, fresh, exam)
        total = np.zeros_like(stack)
        for row, (i, j) in zip(base, PAIRS, strict=True):
            total[i] += row
            total[j] -= row
        banks = dict(stack=stack, sum=total, vote=votes, review=revised)
        yield dict(seed=seed, mode=mode, late=forecast, split=J['digest'](slots),
                   arms={k: summarize(v, exam, truth) for k, v in banks.items()})


def compare(raw, expected):
    if J['wire'](expected)+b'\n' != raw:
        raise ValueError('different JN evidence')


def verify(record, folder=None):
    if folder is None:
        name, data = 'uci', J['ja']['read'](None)
    else:
        name, *data = runpy.run_path(str(HERE/'verify_inputs.py'))['load'](folder, 'jn')
    start = {'uci': 27724, 'fashion': 27732, 'kmnist': 27740}[name]
    beta = J['jc']['frozen']()
    doc = dict(version=1, name=name, fit=J['jc']['FIT'], size=len(data[-1]),
               rows=[r for seed in range(start, start+8) for r in school(seed, data, beta)])
    compare(Path(record).read_bytes(), doc)
    print('PT11JN', name, 'verified 32 conditions, 128 heads and', 64*45*len(data[-1]), 'votes')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('record', nargs='?', default=HERE/'jn.json')
    parser.add_argument('folder', nargs='?')
    args = parser.parse_args()
    verify(args.record, args.folder)
