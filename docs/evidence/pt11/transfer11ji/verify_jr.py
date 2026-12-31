"""Reconstruct every JR expense, prefix and route from the two reference schools."""
import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random
import runpy
import struct

import numpy as np

HERE = Path(__file__).resolve().parent
REF = runpy.run_path(str(HERE.parent/'judge11jc'/'verify_jg.py'))


def stamp(data):
    return sha256(data).hexdigest()


def wire(tasks, dim, bank=None):
    kind = b'JG1Q' if bank is None else b'JG1A'
    blob = struct.pack('<4sHH', kind, dim, len(tasks))
    for i, j in tasks:
        blob += struct.pack('<BH', i, 2**j)
    if bank is not None:
        blob += bank.astype('<i4').tobytes()
    return blob + sha256(blob).digest()


def orders(seed, c):
    pairs = list(combinations(range(10), 2))
    adjacent = sorted(pairs, key=lambda p: (min(p[1]-p[0], 10+p[0]-p[1]),
                                             p[0] if p[1]-p[0] <= 5 else p[1]))
    ranked = sorted(pairs, key=lambda p: -int(c[p]+c[p[::-1]]))
    sample = random.Random(f'jr-order-{seed}').sample(pairs, 45)
    return dict(cycle=adjacent, ranked=ranked, random=sample,
                jg=[(i, a[0]) for i, a in REF['tasks'](c)['learn2']])


def rebuild(seed, x, y, exam, truth):
    bins = [[] for _ in range(10)]
    for i, cls in enumerate(y):
        bins[cls].append(i)
    block = np.stack([x[random.Random(f'jr-{seed}-{k}').sample(ids, 83)] for k, ids in enumerate(bins)])
    if len(set(map(bytes, np.vstack((exam, block.reshape(830, -1)))))) != len(exam)+830:
        raise ValueError('reused rows')

    def teacher(n):
        return REF['fit'](block[:, 54:54+n].reshape(10*n, -1), np.eye(10).repeat(n, 0))

    early = REF['margins'](teacher(3), block[:, 57:77].reshape(200, -1)).argmax(1)
    c = np.bincount(np.repeat(np.arange(10)*10, 20)+early, minlength=100).reshape(10, 10)
    ranked = orders(seed, c)
    before, after = teacher(23), teacher(29)
    later, targets = block[:, 77:].reshape(60, -1), np.repeat(np.arange(10), 6)
    local = REF['margins'](before, later).argmax(1)
    initial = int(np.count_nonzero(local == targets))
    complete = ranked['ranked'] + [p for p in ranked['jg'] if p[0] > p[1]]
    teachers = [REF['train_teacher'](t, [(a, [b]) for a, b in complete])
                for t in (block[:, :24], block[:, 24:48])]
    fused, _ = REF['combine'](teachers, True)
    arms = {}

    def arm(name, choices, sizes, tolerance):
        prior, hit = 0, initial
        steps = []
        first = None
        duties = []
        weights = None
        for n in sizes:
            order = choices[prior:n]
            idx = [complete.index(pair) for pair in order]
            packets = [wire(order, x.shape[1])] + [wire(order, x.shape[1], w[idx]) for w in teachers]
            weights = fused[[complete.index(p) for p in choices[:n]]]
            duties = [(a, [b]) for a, b in choices[:n]]
            trace = REF['infer'](before, duties, weights, later)
            if first is None:
                first = stamp(trace[:, 4].tobytes())
            good = int((trace[:, 4] == targets).sum())
            steps.append(dict(bytes=len(packets[0])+sum(map(len, packets)), sent=list(map(stamp, packets)), count=n,
                              hit=good, delta=good-hit, route=stamp(trace.tobytes())))
            if good < hit+tolerance:
                break
            prior, hit = n, good
        arms[name] = dict(steps=steps, count=len(duties), cost=sum(row['bytes'] for row in steps),
                          first=first, before=REF['record'](before, duties, weights, exam, truth, c),
                          after=REF['record'](after, duties, weights, exam, truth, c))

    budgets = [1, 3, 5, 10, 20, 45]
    for key in ('cycle', 'random', 'ranked'):
        for count in budgets:
            arm(key+str(count), ranked[key], [count], 0)
    arm('jg', ranked['jg'], [10], 0)
    arm('local', [], [], 0)
    arm('adaptive', ranked['ranked'], budgets, 0)
    arm('strict', ranked['ranked'], budgets, 1)
    return dict(seed=seed, early=stamp(early.astype('u1').tobytes()), confusion=c.tolist(),
                orders={k: [[a, 2**b] for a, b in v] for k, v in ranked.items()}, arms=arms)


def verify(record, folder=None):
    if folder is None:
        name, data = 'uci', REF['read'](None)
    else:
        name, *data = runpy.run_path(str(HERE/'verify_inputs.py'))['load'](folder, 'jr')
    seed = {'uci': 27816, 'fashion': 27824, 'kmnist': 27832}[name]
    raw = Path(record).read_bytes()
    doc = json.loads(raw)
    if raw != (json.dumps(doc, sort_keys=True, separators=(',', ':'))+'\n').encode():
        raise ValueError('noncanonical evidence')
    expected = dict(name=name, version=1, size=697 if name == 'uci' else 1000,
                    schools=[rebuild(k, *data) for k in range(seed, seed+8)])
    REF['compare'](doc, expected, 'PT11JR')
    print('PT11JR verified', name, '8 schools, 176 arms and 352 deployments')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('record', nargs='?', default=HERE/'jr.json')
    parser.add_argument('folder', nargs='?')
    args = parser.parse_args()
    verify(args.record, args.folder)
