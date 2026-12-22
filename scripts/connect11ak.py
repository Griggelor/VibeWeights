"""Exploratory only. Can the source validation split hide a usable factor?"""
import json
import sys
import numpy as np
from vibeweights.course11ak import teach, observe, schedule
from vibeweights.roles11ak import examples, task


def components(codes):
    parent = list(range(12))
    def root(k):
        while parent[k] != k:
            k = parent[k]
        return k
    for v in codes:
        parent[root(v//6)] = root(v%6+6)
    return len({root(v) for v in range(12)})


def connected(codes, seed):
    """Use only the graph of offered teaching pairs. Keep all duplicates together."""
    rng = np.random.default_rng(seed)
    unique, ix = np.unique(codes, return_inverse=True)
    for _ in range(256):
        folds = (rng.permutation(len(unique)) % 3)[ix]
        if all(components(codes[folds != f]) == 1 for f in range(3)):
            return folds
    raise ValueError('no connected split')


def compare(seed, ly, ty, lesson, test):
    source = examples(seed, 0, ly, False)
    target = examples(seed, 1, ly, False)
    exam = examples(seed, 1, ty, True)
    ids, truth, old, codes = source
    out = []
    for split in [old] + [connected(codes, 7391+i) for i in range(8)]:
        row = dict(parts=[components(codes[split != f]) for f in range(3)])
        for k, name in enumerate(('less', 'greater', 'group')):
            result = task(k, (ids, truth, split, codes), target, exam, lesson, [test])
            row[name] = [result['method'], result['warm'][-1][0], result['cv']['factor']]
        out.append(row)
    return out


if __name__ == '__main__':
    from material11ak import material
    train, monitor, lesson, test, _, manifest, _ = material(*sys.argv[1:])
    ly, ty = ([y for _, y in v] for v in (lesson, test))
    for seed in (16521, 16522, 17521, 17522):
        (net, _), _ = teach('gain', seed, train, monitor, schedule(seed, train))
        ideal = compare(seed, ly, ty, [np.eye(6)[y] for y in ly], [np.eye(6)[y] for y in ty])
        real = compare(seed, ly, ty, observe(net, lesson), observe(net, test))
        print('PT11AK CONNECT ' + json.dumps(dict(seed=seed, manifest=manifest, ideal=ideal, gain=real)))
