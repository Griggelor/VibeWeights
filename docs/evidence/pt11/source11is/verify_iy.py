"""Reconstruct IY from image arrays, with no learner or application imports.

Use the scalar IS reference, the primal ridge equations, and direct vote counts.
"""
from functools import lru_cache
import gzip
from io import BytesIO
from hashlib import sha256
from importlib.util import find_spec
from itertools import combinations
import json
from math import sumprod
from pathlib import Path
from random import Random
import runpy
import sys

import numpy as np


HERE = Path(__file__).resolve().parent
ref = runpy.run_path(str(HERE/'verify_is.py'))
wire, digest, normal, axis, linear, evidence, transform, rate, credits = (
    ref[k] for k in ('wire', 'digest', 'normal', 'axis', 'lin', 'evidence', 'transform', 'rate', 'credits'))
PAIRS = tuple(combinations(range(10), 2))
ARMS = 'is fixed if gate_if gp2 mistakes mean own ridge ridge_mean reverse one none'.split()


def read(path):
    if path is None:
        source = Path(find_spec('sklearn').origin).parent/'datasets'/'data'/'digits.csv.gz'
        rows = [list(map(int, row.split(b','))) for row in gzip.decompress(source.read_bytes()).splitlines()]
        records = np.array(rows, np.int64)
        if (records.shape != (1797, 65) or records.min() < 0 or records.max() > 16 or
                sha256(records.astype('u1').tobytes()).hexdigest() !=
                '68aea062d35a127749050fa0e52dca09d6569ac08092c925610e0954e172dde2'):
            raise ValueError('unexpected digit collection')
        return records[:1100, :-1], records[:1100, -1], records[1100:, :-1], records[1100:, -1]
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != '3401d35f7b9df67d62c63d52859a4fbbd4df06795a8138352240008a4893ab92':
        raise ValueError('unexpected MNIST archive')
    with np.load(BytesIO(raw), allow_pickle=False) as archive:
        arrays = [archive[k] for k in ('trainx', 'trainy', 't10kx', 't10ky')]
    if (any(x.dtype != np.uint8 for x in arrays) or
            [x.shape for x in arrays] != [(60000, 14, 14), (60000,), (10000, 14, 14), (10000,)]):
        raise ValueError('invalid MNIST arrays')
    x, y, test, goal = [a.astype(np.int64) for a in arrays]
    if max(y.max(), goal.max()) > 9:
        raise ValueError('invalid class')
    used = [0]*10
    indices = []
    for i, label in enumerate(goal):
        if used[label] < 100:
            indices.append(i)
            used[label] += 1
    if used != [100]*10:
        raise ValueError('incomplete test classes')
    return x.reshape(-1,196), y, test[indices].reshape(-1,196), goal[indices]


def split(seed, targets):
    indices = [[i for i, v in enumerate(targets) if v == k] for k in range(10)]
    schools = [Random(f'iy-split-{seed}-{k}').sample(pool, 73) for k, pool in enumerate(indices)]
    if len(set(i for group in schools for i in group)) != 730:
        raise ValueError('reused training index')
    return schools


def ridge(records):
    # Solve in feature space. The regularizer is the mean squared example norm.
    rows, labels = zip(*records, strict=True)
    x = np.asarray(rows, dtype=np.float64)
    gram = x.T @ x
    gram.flat[::len(gram)+1] += (x*x).sum()/len(records)
    return tuple(round(float(c)*10**9) for c in np.linalg.solve(gram, x.T@labels))


def lessons(x, selected, seed, j):
    a, b = PAIRS[j]
    center = tuple(x[selected[a][64:67]+selected[b][64:67]].sum(axis=0).tolist())
    def pull(lo, hi):
        return tuple((tuple((6*x[i]-center).tolist()), sign)
                     for sign, k in ((1, a), (-1, b)) for i in selected[k][lo:hi])
    own = pull(64, 67)
    visits = list(pull(67, 73))
    Random(f'iy-events-{seed}-{j}').shuffle(visits)
    given = (pull(0,32), pull(32,64))
    if len({r for r, _ in (*own, *visits)}) != 18:
        raise ValueError('duplicate own image')
    return center, own, tuple(visits), given


def invert(values):
    return tuple(-v for v in values)


def compute(first, path, given, model):
    local = first + path
    learner, adapt, control = model
    base = axis(local)
    axes = tuple(map(axis, given))
    local_fit = ridge(local)
    source_fit = tuple(map(ridge, given))

    @lru_cache(maxsize=10)
    def calibrated(offers):
        features, _, _, trace = evidence(first, offers, path)
        grant = credits(learner, features)
        matrix, bank = transform(first, offers, path, grant, True)
        return tuple(sumprod(r, adapt) for r in matrix), bank, grant, trace

    def apply(fault):
        def perturb(group):
            return tuple(invert(row) if i == fault else row for i, row in enumerate(group))
        donors = perturb(axes)
        main, bank, grant, trace = calibrated(donors)
        def fixed(grants):
            rows, _ = transform(first, donors, path, grants)
            return tuple(sumprod(r, control) for r in rows)
        scores = [rate(row, local) for row in donors]
        count = tuple(1000*int(u > 0) for u in scores)
        oriented = tuple(invert(r) if v < 0 else r for v, r in zip(scores, donors, strict=True))
        def mixture(own, sources):
            return linear(tuple(map(normal, (own, *sources))), (1, 1, 1))
        earlier = ref['io']['simulate'](first, donors, path)[1]
        weights = (main, fixed((1000,1000)), earlier, bank, ref['gp'](base, len(local), donors),
                   fixed(count), mixture(base, donors), base, local_fit,
                   mixture(local_fit, perturb(source_fit)), calibrated(oriented)[0],
                   calibrated(donors[1:])[0], calibrated(())[0])
        return weights, grant, trace, scores
    return apply


def tally(answers, goal, damaged):
    """Expand to the winning digit per pair, then count votes digit by digit."""
    left, right = np.array(PAIRS).T
    if answers.shape != (len(goal), 45) or not np.isin(answers, (0, 1)).all():
        raise ValueError('incomplete vote matrix')
    chosen = np.where(answers, right, left)
    totals = np.array([(chosen == i).sum(axis=1) for i in range(10)])
    maximum = totals.max(axis=0)
    # Walk high to low, overwriting an earlier winner on a tie.
    best = np.full(len(goal), -1)
    for k in reversed(range(10)):
        best[totals[k] == maximum] = k
    ties = int(((totals == maximum).sum(axis=0) > 1).sum())
    matrix = np.zeros((10, 10), dtype=np.int64)
    np.add.at(matrix, (goal, best), 1)
    hits = (chosen == goal[:, None]).sum(axis=0)
    unaffected = sum(int(v) for j, v in enumerate(hits) if j not in damaged)
    return [int(np.trace(matrix)), ties, int(hits.sum()), unaffected, matrix.tolist(),
            sha256(answers.astype(np.uint8).tobytes()).hexdigest()]


def school(seed, data, model):
    x, y, exam, goal = data
    partition = split(seed, y)
    if len({x[i].tobytes() for school in partition for i in school}) != 730:
        raise ValueError('duplicate image in the 730 records')
    order = Random(f'iy-bad-{seed}').sample(range(45),45)
    plans = []
    for j in range(len(PAIRS)):
        center, first, path, given = lessons(x, partition, seed, j)
        build = compute(first, path, given, model)
        def entry(side):
            weights, grant, _, _ = build(side)
            # Bound absolute partial sums before using vectorized integer products.
            samples = 6*exam-center
            bound = int(abs(samples).max())*max(sum(map(abs, row)) for row in weights)
            if bound > np.iinfo(np.int64).max:
                raise ArithmeticError('unsafe integer vote')
            bits = samples @ np.asarray(weights, dtype=np.int64).T < 0
            return weights, grant, bits
        natural = entry(-1)
        disturbed = entry(Random(f'iy-side-{seed}-{j}').randrange(2))
        if natural[0][-1] != disturbed[0][-1]:
            raise ValueError('source retained after removal')
        plans.append((natural, disturbed))
    result = []
    for n in (0, 15, 45):
        damaged = set(order[:n])
        selected = [options[int(j in damaged)] for j, options in enumerate(plans)]
        models, grants, votes = zip(*selected, strict=True)
        weights = tuple(zip(*models, strict=True))
        scores = [tally(v, goal, damaged) for v in np.asarray(votes).transpose(2, 1, 0)]
        result.append([seed, n, digest(partition), digest(grants), digest(weights), scores])
    return result


def check(data: bytes, path=None):
    raw = (HERE/'is.json').read_bytes()
    source = json.loads(raw)
    previous = (ref['OLD']/'io.json').read_bytes()
    if (sha256(raw).hexdigest() != 'e9f43817662336d4ac95a7cf8880d4cc689e0b9d0e5cf07507e7e361ee78bbfa'
            or sha256(previous).hexdigest() != source['base']
            or tuple(json.loads(previous)['beta_gp2']) != ref['io']['FIT']):
        raise ValueError('different IS or GP2 coefficients')
    model = tuple(tuple(source[k]) for k in ('gates', 'motion', 'control'))
    images = read(path)
    name = 'uci' if path is None else 'mnist'
    expected = dict(schema='vw-ink-1', published=0, base=sha256(raw).hexdigest(), dataset=name,
                    size=len(images[3]), arms=ARMS, rows=[])
    observed = json.loads(data)
    if (type(observed) is not dict or type(observed.get('rows')) is not list
            or len(observed['rows']) != 24 or wire({**observed, 'rows': []}) != wire(expected)):
        raise ValueError('wrong IY manifest')
    for seed in range(27520, 27528):
        for row in school(seed, images, model):
            other = observed['rows'][len(expected['rows'])]
            if wire(row) != wire(other):
                raise ValueError(f'incorrect IY data for school {seed}, {row[1]} switched pairs')
            expected['rows'].append(row)
    if data != wire(expected)+b'\n':
        raise ValueError('noncanonical IY record')
    print(f'PT11IY {name} OK · 8 Schulen, 3 Störungsgrade, 13 Arme, {len(images[3])} Prüfbilder')


if __name__ == '__main__':
    if len(sys.argv) > 3:
        raise SystemExit('usage: verify_iy.py [digits.npz [iy_mnist.json]]')
    archive = Path(sys.argv[1]) if len(sys.argv)>1 else None
    record = (Path(sys.argv[2]) if len(sys.argv)>2
              else HERE/('iy_mnist.json' if archive is not None else 'iy.json'))
    check(record.read_bytes(), archive)
