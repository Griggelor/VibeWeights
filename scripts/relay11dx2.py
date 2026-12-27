"""Study native transfer on 30 unlabelled lessons outside each teacher's fit."""
from hashlib import sha256
import argparse
from pathlib import Path
import random
import sys

import numpy as np

import native11dx as dx
import study11du as du
from vibeweights.tensor11cn import parse_json
from vibeweights.triad11du import Head, target


ARMS = ('local', 'local_input', 'local_random', 'local_shifted', 'local_r2')
N = 18
SEEDS = range(32)


def project(x, z, labels):
    """Learn a teacher on the prefix and let it predict only on the suffix."""
    n = len(labels)
    if x.shape[:2] != z.shape[:2] or not 0 < n < len(x) or labels.shape != (n, 3, 3):
        raise ValueError('bad lesson partition')
    extra = z[n:] @ dx.ridge(z[:n], labels)
    y = np.concatenate((labels, extra))
    return dx.ridge(x, y)


def students(data, native, inputs, seed):
    order = list(range(len(data)))
    random.Random(seed).shuffle(order)
    frames = [data[i][0] for i in order]
    keys, local = dx.design(frames)
    labels = np.eye(3)[np.stack([target(*data[i]) for i in order[:N]])]-1/3
    variants = dx.variants(local, native[order], inputs[order], N)
    heads = {k: dx.head(keys, project(local, variants[k], labels)) for k in ARMS}
    expected = dx.ridge(local[:N], labels)
    np.testing.assert_allclose(project(local, local, labels), expected, atol=1e-12, rtol=0)
    heads["local"] = dx.head(keys, expected)
    return heads, order[:N]


def reports():
    sets = []
    for second in (False, True):
        frames, cases = dx.reserve(second)
        gold = {}
        for _, idx, text, (a, v, b) in cases:
            f = du.parse(text, du.NAMES)
            event = frames[idx].event((f.people.index(a), f.people.index(b)))
            if v != f.verb or gold.setdefault(idx, event) != event:
                raise ArithmeticError('ambiguous template label')
        sets.append((frames, [gold[i] for i in range(len(frames))]))
    return sets


def scores(models, split):
    frames, gold = split
    rows = [[model.predict(f) for f in frames] for model in models]
    stats = [dx.score(row, gold) for row in rows]
    return dict(correct=sum(r['correct'] for r in stats), wrong=sum(r['wrong'] for r in stats),
                skipped=sum(r['skipped'] for r in stats), cost=sum(r['cost'] for r in stats),
                per_seed=[r['cost'] for r in stats], pin=du.lab.digest(rows))


def study(front, root, replay):
    from features11dx import FRONT, MLP, features
    data = du.material()
    native, inputs = [], []
    with features(front) as extract:
        for f, _, _ in data:
            req = dx.request(dx.normalize(f))
            native.append(extract(*req))
            inputs.append(extract.inputs(*req))
        work = extract.stats
    native, inputs = np.stack(native), np.stack(inputs)
    if work['calls'] != 48 or not work['routed_macs'] or np.array_equal(native, inputs):
        raise ArithmeticError('missing native context')
    pool = {k: [] for k in ARMS}
    pins, selected = [], []
    for seed in SEEDS:
        heads, indices = students(data, native, inputs, seed)
        selected.append(indices)
        for k, head in heads.items():
            pool[k].append(head)
        raw = heads[dx.MAIN].pack()
        pins.append(sha256(raw).hexdigest())
        path = root/f'{seed}.du'
        if replay:
            if path.read_bytes() != raw:
                raise ArithmeticError('recipient changed')
        else:
            with path.open('xb') as f:
                f.write(raw)
    results = {}
    for split, cases in zip(dx.SPLITS, reports(), strict=True):
        results[split] = {k: scores(models, cases) for k, models in pool.items()}
    improved = all(all(r[dx.MAIN]['cost'] < r[k]['cost'] and r[dx.MAIN]['wrong'] <= r[k]['wrong']
                       for k in ARMS if k != dx.MAIN) for r in results.values())
    return dict(schema='vw-dx2-1', front=FRONT, mlp=MLP, work=work, selected=du.lab.digest(selected),
                labels=N, unlabelled=len(data)-N, seeds=len(SEEDS), pins=pins,
                distinct={k: sum(m.pack() != l.pack() for m, l in zip(pool[k], pool['local'],
                                                                       strict=True))
                          for k in ARMS}, results=results, improves=improved)


def verify(front, root):
    if front.exists() or front.is_symlink() or 'features11dx' in sys.modules:
        raise ValueError('donor still present')
    report = parse_json((root/'relay.json').read_bytes())
    models = [Head.load(root/f'{seed}.du', pin)
              for seed, pin in zip(SEEDS, report['pins'], strict=True)]
    for key, cases in zip(dx.SPLITS, reports(), strict=True):
        if scores(models, cases) != report['results'][key][dx.MAIN]:
            raise ArithmeticError('recipient predictions changed')
    print('VWINFO independent reload', len(models), 'heads, block calls 0')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('run', 'replay', 'verify'))
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--front', required=True, type=Path)
    args = parser.parse_args()
    if args.stage == 'verify':
        verify(args.front, args.out)
    else:
        args.out.mkdir(exist_ok=True)
        again = args.stage == 'replay'
        du.lab.emit(args.out/'relay.json', study(args.front, args.out, again), again)
