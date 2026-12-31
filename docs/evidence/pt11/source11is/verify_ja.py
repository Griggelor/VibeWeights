"""Reconstruct JA/JB independently from the digit collections.

Use IY's primal fits and vote audit, IS's scalar reference and exact normal
equations for the new regression. No experiment or deployed model imports.
"""
from hashlib import sha256
from io import BytesIO
import json
from math import sumprod
from pathlib import Path
from random import Random
import runpy
import sys

import numpy as np


HERE = Path(__file__).resolve().parent
iy = runpy.run_path(str(HERE/'verify_iy.py'))
ref = iy['ref']
pairs, wire, digest, normal, axis, ridge, invert, tally = (
    iy[k] for k in ('PAIRS', 'wire', 'digest', 'normal', 'axis', 'ridge', 'invert', 'tally'))
rnd, sign = ref['rnd'], ref['sign']


def read(path):
    if path is None:
        return iy['read'](None)
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != '3401d35f7b9df67d62c63d52859a4fbbd4df06795a8138352240008a4893ab92':
        raise ValueError('unexpected AV archive')
    with np.load(BytesIO(raw), allow_pickle=False) as archive:
        train, labels, test, goal = [archive[k].astype(np.int64)
                                     for k in ('trainx', 'trainy', 't10kx', 't10ky')]
    used = [0]*10
    selected = []
    for i, digit in enumerate(goal):
        if 100 <= used[digit] < 300:
            selected.append(i)
        used[digit] += 1
    if len(selected) != 2000:
        raise ValueError('incomplete test classes')
    return train.reshape(60000, 196), labels, test[selected].reshape(2000, 196), goal[selected]


def partition(seed, y):
    pools = [[] for _ in range(10)]
    for i, digit in enumerate(y):
        pools[digit].append(i)
    offset = 1000 if len(y) == 60000 else 0
    chosen = [Random(f'ja-split-{seed}-{k}').sample(pool[offset:], 81) for k, pool in enumerate(pools)]
    if len({i for group in chosen for i in group}) != 810:
        raise ValueError('non-disjoint lessons')
    return chosen


def prepare(seed, x, selected, teach=False):
    if len({x[i].tobytes() for group in selected for i in group}) != 810:
        raise ValueError('duplicate image in the 810 records')
    school = []
    for j, (a, b) in enumerate(pairs):
        center, first, path, given = iy['lessons'](x, selected, seed, j)
        extra = ()
        if teach:
            extra = tuple((tuple((6*x[i]-center).tolist()), label)
                          for digit, label in ((a, 1), (b, -1)) for i in selected[digit][73:81])
        school.append((center, first, path, tuple(map(axis, given)), tuple(map(ridge, given)),
                       ridge(first+path), extra))
    return school


def fault(seed, j, mode):
    if mode != 3:
        return mode
    rank = Random(f'ja-order-{seed}').sample(range(45),45).index(j)
    return (1, 2, 0)[rank//15]


def donors(school, seed, j, mode):
    side = Random(f'ja-side-{seed}-{j}').randrange(2)
    kind = fault(seed, j, mode)
    unrelated = [i for i, pair in enumerate(pairs) if set(pair).isdisjoint(pairs[j])]
    other = Random(f'ja-other-{seed}-{j}').choice(unrelated)
    def replace(k):
        rows = list(school[j][k])
        if kind == 1:
            rows[side] = invert(rows[side])
        elif kind == 2:
            rows[side] = school[other][k][side]
        return tuple(rows)
    return replace(3), replace(4)


def baseline(first, path, directions, model):
    gates, motion = model
    features = ref['evidence'](first, directions, path)[0]
    amounts = ref['credits'](gates, features)
    rows = ref['transform'](first, directions, path, amounts)[0]
    return tuple(sumprod(z, motion) for z in rows)

ARMS = 'learn positive no_local one flip empirical accept mean local is'.split()


def describe(own, sources, lessons):
    normalized = tuple(map(normal, sources))
    summed = tuple(map(sum, zip(*normalized, strict=True)))
    def quality(weights):
        return [label*sign(weights, x) for x, label in lessons]
    current = quality(summed)
    for i, q in enumerate(sources):
        peers = [r for k, r in enumerate(sources) if k != i]
        removed = tuple(x-y for x, y in zip(summed, normalized[i], strict=True))
        a = rnd(100*sum(quality(q)), len(lessons))
        b = ref['cos'](q, own)
        c = ref['avg']([ref['cos'](q, r) for r in peers])
        d = rnd(50*(sum(current)-sum(quality(removed))), len(lessons))
        e = ref['avg']([ref['rate'](r, lessons) for r in peers])
        u, v, w, z = map(abs, (a, b, c, e))
        cross = tuple(item//100 for item in (a*u, b*v, c*e, a*w, b*w, a*z, c*z))
        yield (100, a, b, c, d, e, u, v, w, z, *cross)


def calibrate(x, y):
    """Collapse all 16 identical designs, accumulating signed outcomes before solving."""
    size = 17
    gram = [[2000000*int(i == j) for j in range(size)]+[0] for i in range(size)]
    for seed in range(27528, 27536):
        school = prepare(seed, x, partition(seed, y), teach=True)
        for j, (_, initial, visits, _, _, local, probes) in enumerate(school):
            for mode in range(3):
                offers = donors(school, seed, j, mode)[1]
                for q, features in zip(offers, describe(local, offers, initial+visits), strict=True):
                    gain = sum(sign(q, image)*label for image, label in probes)
                    rhs = 10**9*gain
                    for i, a in enumerate(features):
                        gram[i][-1] += rhs*a
                        for k, b in enumerate(features):
                            gram[i][k] += len(probes)*a*b
    return ref['io']['solve'](gram)


def responses(school, seed, j, mode, beta, model):
    _, initial, path, _, _, local, _ = school[j]
    directions, offers = donors(school, seed, j, mode)
    def assess(given):
        for row in describe(local, given, initial+path):
            yield min(1000, max(-1000, rnd(sumprod(row, beta), 10**6))), row[1]
    learned, scores = zip(*assess(offers), strict=True)
    (last, _), = assess(offers[1:])
    mean = (1000, 1000)
    empirical = tuple(10*v for v in scores)
    def blend(a, b, own=1000):
        return tuple(own*x + a*y + b*z for x, y, z in
                     zip(normal(local), normal(offers[0]), normal(offers[1]), strict=True))
    weights = (blend(*learned), blend(*(max(0, v) for v in learned)), blend(*learned, 0),
               blend(0,last), blend(*(1000 if v >= 0 else -1000 for v in scores)),
               blend(*empirical), blend(*(max(0, v) for v in empirical)),
               blend(*mean), blend(0,0), baseline(initial, path, directions, model))
    return weights, learned


def evaluate(seed, data, beta, model):
    x, y, exam, goal = data
    slots = partition(seed, y)
    school = prepare(seed, x, slots)
    variants = []
    for j in range(45):
        inputs = 6*exam-school[j][0]
        maximum = int(abs(inputs).max())
        outputs = []
        for mode in range(3):
            weights, grants = responses(school, seed, j, mode, beta, model)
            if maximum*max(sum(map(abs, row)) for row in weights) >= 2**63:
                raise ArithmeticError('unsafe accumulation')
            answers = inputs @ np.asarray(weights, dtype=np.int64).T < 0
            outputs.append((weights, grants, answers))
        variants.append(outputs)
    rows = []
    for mode in range(4):
        choice = [fault(seed, j, mode) for j in range(45)]
        altered = {j for j, k in enumerate(choice) if k}
        selected = [group[k] for group, k in zip(variants, choice, strict=True)]
        models, grants, votes = zip(*selected, strict=True)
        weights = tuple(zip(*models, strict=True))
        outcomes = [tally(matrix, goal, altered) for matrix in np.asarray(votes).transpose(2, 1, 0)]
        rows.append([seed, mode, digest(slots), digest(grants), digest(weights), outcomes])
    return rows


def check(data: bytes, path=None):
    raw = (HERE/'is.json').read_bytes()
    base = sha256(raw).hexdigest()
    if base != 'e9f43817662336d4ac95a7cf8880d4cc689e0b9d0e5cf07507e7e361ee78bbfa':
        raise ValueError('IS calibration changed')
    source = json.loads(raw)
    model = tuple(tuple(source[k]) for k in ('gates', 'motion'))
    images = read(path)
    if path is None:
        beta = calibrate(*images[:2])
        first = 27536
    else:
        stored = json.loads((HERE/'ja.json').read_bytes())
        if (stored['dataset'] != 'uci' or stored['base'] != base or stored['schema'] != 'vw-orient-1'
                or len(stored['beta']) != 17 or any(type(c) is not int for c in stored['beta'])):
            raise ValueError('unbound UCI coefficients')
        beta = tuple(stored['beta'])
        first = 27544
    # Pin only the exact UCI fit, before any use of MNIST scores.
    if digest(beta) != '31cb4167141626c40808239d791c1b6f18669b70ecae31feafe1e8911bf7110e':
        raise ValueError('unexpected UCI training result')
    name = 'uci' if path is None else 'mnist'
    expected = dict(schema='vw-orient-1', published=0, base=base, dataset=name, beta=beta,
                    size=len(images[3]), arms=ARMS, rows=[])
    observed = json.loads(data)
    if (type(observed) is not dict or type(observed.get('rows')) is not list
            or len(observed['rows']) != 32 or wire({**observed, 'rows': []}) != wire(expected)):
        raise ValueError('wrong JA manifest or calibration')
    for seed in range(first, first+8):
        for row in evaluate(seed, images, beta, model):
            if wire(row) != wire(observed['rows'][len(expected['rows'])]):
                raise ValueError(f'wrong JA result in school {seed}, condition {row[1]}')
            expected['rows'].append(row)
    if data != wire(expected)+b'\n':
        raise ValueError('noncanonical JA record')
    print(f'PT11JA/JB {name} OK · 8 Schulen, 4 Lagen, 10 Arme, {len(images[3])} Prüfbilder')


if __name__ == '__main__':
    if len(sys.argv) > 3:
        raise SystemExit('usage: verify_ja.py [digits.npz [ja_mnist.json]]')
    archive = Path(sys.argv[1]) if len(sys.argv)>1 else None
    record = (Path(sys.argv[2]) if len(sys.argv)>2
              else HERE/('ja_mnist.json' if archive is not None else 'ja.json'))
    check(record.read_bytes(), archive)
