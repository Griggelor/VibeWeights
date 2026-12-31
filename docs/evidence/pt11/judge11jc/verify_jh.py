"""Reconstruct JH independently from images. Score the two stages separately."""
import json
from math import sumprod
from pathlib import Path
from random import Random
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
jc = runpy.run_path(str(HERE/'verify_jc.py'))
ja = jc['v']
pairs, normal, wire, digest, ridge = (jc[k] for k in ('pairs', 'normal', 'wire', 'digest', 'ridge'))
ARMS = 'stack vote review sum local29 local20 self mean one'.split()


def packed(rows):
    return wire(['gm-linear-1', sorted((str(i), r) for i, r in enumerate(rows.tolist()))])


def summary(scores, heads, truth):
    if scores.shape != (len(truth), 10):
        raise ValueError('incomplete scores')
    predicted = scores.argmax(axis=1)
    ties = np.count_nonzero((scores == scores.max(axis=1)[:, None]).sum(axis=1) > 1)
    matrix = np.zeros((10, 10), dtype=int)
    np.add.at(matrix, (truth, predicted), 1)
    return [int(matrix.trace()), int(ties), matrix.tolist(), digest(scores.tolist()), len(packed(heads))]


def exact(a, b):
    """Integer product with independent magnitude guard before computing scores."""
    limit = max(abs(int(a.min())), abs(int(a.max()))) * max(abs(int(b.min())), abs(int(b.max())))
    if limit * a.shape[-1] >= 2**63:
        return (a.astype(object) @ b.astype(object)).astype(np.int64)
    return a @ b


def voting(heads, exam, truth):
    tests = np.column_stack((exam, np.ones(len(exam), dtype=int)))
    left, right = np.array(pairs).T
    winners = np.where(exact(tests, heads.T) < 0, right, left)
    return summary(np.column_stack([(winners == k).sum(axis=1) for k in range(10)]), heads, truth)


def learn(train, exam, truth, base=None):
    """Evaluate integer scores in decision space and compare the folded model."""
    n = len(train)
    def augment(data):
        return np.pad(data, ((0, 0), (0, 1)), constant_values=1)
    def values(data):
        return data if base is None else exact(augment(data), base.T)
    z = values(train)
    total = z.sum(axis=0)
    design = (n*z-total).astype(float)/n
    if base is not None:
        design /= 10**6
    # Dual reconstruction in sample space, independently of the primal learner.
    gram = design @ design.T
    gram.flat[::n+1] += (design*design).sum()/n
    target = np.eye(10).repeat(n//10, axis=0)
    weights = design.T @ np.linalg.solve(gram, target)
    coefficients = np.round(weights.T * 10**6).astype(np.int64)
    # Compare every rounded coefficient as well as predictions. A feature absent
    # from the panel could otherwise hide a different fitted model.
    primal = design.T @ design
    primal.flat[::len(primal)+1] += np.trace(primal)/n
    projection = np.linalg.solve(primal, design.T @ target)
    if not np.array_equal(coefficients, np.rint(10**6*projection.T).astype(np.int64)):
        raise ArithmeticError('different rounded primal/dual coefficients')
    staged = exact(n*values(exam)-total, coefficients.T)
    if base is None:
        base = np.column_stack((np.eye(train.shape[1], dtype=int), np.zeros(train.shape[1], dtype=int)))
    # Compose in Python integers to exclude wraparound in the reference implementation.
    transform = n*base.astype(object)
    transform[:, -1] -= total
    folded = (coefficients.astype(object) @ transform).astype(np.int64)
    if not np.array_equal(staged, exact(augment(exam), folded.T)):
        raise ArithmeticError('staged scores differ from composition')
    return summary(staged, folded, truth)


def choices(seed, x, slots, beta):
    school = ja['prepare'](seed, x, [s[:81] for s in slots])
    for j, (origin, start, paid, _, _, own, _) in enumerate(school):
        a,b = pairs[j]
        early = start+paid
        full = early + tuple((tuple((6*x[i]-origin).tolist()), sign)
                             for key, sign in ((a, 1), (b, -1)) for i in slots[key][73:])
        late = ridge(full)
        def affine(row):
            return (*[6*t for t in row], -sumprod(origin, row))
        def evaluate(sources, refit=False):
            local, data = (late, full) if refit else (own, early)
            weights = jc['assess'](ja['describe'](local, sources, data), beta)
            return jc['blend'](local, sources, [0, *weights])
        options = []
        for mode in range(3):
            donors = ja['donors'](school, seed, j, mode)[1]
            vote = evaluate(donors)
            mean = jc['blend'](own, donors, [0, 1000, 1000])
            options.append([affine(vote), affine(evaluate(donors, True)),
                            affine(normal(vote)), affine(normal(own)),
                            affine(normal(mean)), affine(normal(evaluate(donors[1:])))])
        yield options


def reconstruct(seed, data, beta):
    pool, y, exam, truth = data
    bins = [[] for _ in range(10)]
    for i, k in enumerate(y):
        bins[k].append(i)
    offset = 1000 if len(pool) == 60000 else 0
    slots = [Random(f'jh-{seed}-{k}').sample(b[offset:], 93) for k, b in enumerate(bins)]
    if len({pool[i].tobytes() for seq in slots for i in seq}) != 930:
        raise ValueError('duplicate pupil')
    previous, fresh = [pool[[i for seq in slots for i in seq[start:]]] for start in (64, 73)]
    wide = learn(previous, exam, truth)
    narrow = learn(fresh, exam, truth)
    table = list(choices(seed, pool, slots, beta))
    signs = np.zeros((10, 45), dtype=np.int64)
    for j, (a, b) in enumerate(pairs):
        signs[a, j], signs[b, j] = 1, -1
    augmented = np.column_stack((exam, np.ones(len(exam), dtype=int)))
    for mode in range(4):
        rows = [options[ja['fault'](seed, j, mode)] for j, options in enumerate(table)]
        vote, review, stack, own, mean, survivor = np.array(rows, dtype=np.int64).transpose(1, 0, 2)
        direct = summary(exact(exact(augmented, stack.T), signs.T), signs @ stack, truth)
        results = [
            learn(fresh, exam, truth, stack),
            voting(vote, exam, truth), voting(review, exam, truth),
            direct, wide, narrow,
            learn(fresh, exam, truth, own), learn(fresh, exam, truth, mean),
            learn(fresh, exam, truth, survivor),
        ]
        yield [seed, mode, digest(slots), results]


def check(raw, path=None):
    beta = jc['frozen']()
    actual = json.loads(raw)
    expected = dict(schema='vw-stack-1', published=0, fit=jc['FIT'], arms=ARMS,
                    dataset='uci' if path is None else 'mnist', size=697 if path is None else 750,
                    rows=[])
    if (type(actual) is not dict or type(actual.get('rows')) is not list
            or len(actual['rows']) != 32 or wire({**actual, 'rows': []}) != wire(expected)):
        raise ValueError('invalid JH metadata')
    data = jc['images'](path, 800, 875)
    first = 27600 if path is None else 27608
    for seed in range(first, first+8):
        for row in reconstruct(seed, data, beta):
            k = len(expected['rows'])
            recorded = actual['rows'][k]
            if wire(recorded) != wire(row):
                if type(recorded) is list and len(recorded) == 4 and type(recorded[3]) is list:
                    for arm, found, rebuilt in zip(ARMS, recorded[3], row[3]):
                        if wire(found) != wire(rebuilt):
                            raise ValueError(f'JH {seed}/{row[1]}: {arm} differs')
                raise ValueError(f'JH {seed}/{row[1]}: invalid selection or record')
            expected['rows'].append(row)
    if wire(expected) + b'\n' != raw:
        raise ValueError('noncanonical JH report')
    print('JH OK', expected['dataset'], len(expected['rows']), 'schools x conditions')


if __name__ == '__main__':
    if len(sys.argv) > 3:
        raise SystemExit('usage: verify_jh.py [record [digits.npz]]')
    check((Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'jh.json').read_bytes(),
          sys.argv[2] if len(sys.argv)>2 else None)
