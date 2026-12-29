"""Reconstruct the GT experiment using only seeds and independent GP arithmetic."""
from pathlib import Path
from random import Random
import runpy

gp = runpy.run_path(str(Path(__file__).with_name('verify_gp.py')))
gh, wire, digest, WORDS = (gp[k] for k in ('gh', 'wire', 'digest', 'WORDS'))
WORLDS = ('same', 'permuted', 'conflict', 'fault')
ARMS = ('round', 'target', 'raw_mean', 'raw_gh', 'random', 'mean', 'gh', 'probe', 'selected')
PIN = '40bd9d1948eaf53aba1acfea51ec8251535a30309925186022c3c0172df8713e'


def transform(row, order):
    return [sign*row[index] for index, sign in order]


def calibration(seed, order, damaged, random):
    if random:
        rng = Random(f'gt-random-{seed}')
        rows = [[rng.choice((-2, 2)) for _ in range(9)] for i in range(6)]
    else:
        cols = [(2, *[2 if j & (1 << k) else -2 for k in range(4)],
                 2*(-1)**j.bit_count()) for j in range(9)]
        rows = list(zip(*cols))
    results = [transform(r, order) for r in rows]
    if damaged:
        q, i = divmod(Random(f'gt-error-{seed}').randrange(54), 9)
        results[q][i] *= -1
    # Solve all signed column matches by exhaustive comparison.
    found = []
    for out in zip(*results):
        valid = [(i, s) for i in range(9) for s in (-1, 1)
                 if all(row[i]*s == v for row, v in zip(rows, out))]
        if len(valid) != 1:
            return False
        found.append(valid[0])
    if len(set(j for j, s in found)) < 9:
        return False
    if order != found:
        raise ArithmeticError('false alignment')
    return True


def trial(seed, world, data, canonical, extra):
    rng = Random(f'gt-axes-{seed}')
    order = [(j, rng.choice((-1, 1))) for j in rng.sample(range(9), 9)]
    if world == 'same':
        order = [(j, 1) for j in range(9)]
    raw = {key: transform(values, order) for key, values in canonical.items()}
    accepted = [calibration(seed, order, world == 'fault', b) for b in (True, False)]
    costs, paths, plans, posts = [], [], [], []
    for j, mode in enumerate(('round', 'target', 'uniform', 'gh', 'uniform',
                              'uniform', 'gh', 'selected', 'uniform')):
        aligned = j >= 4 and accepted[int(j > 4)]
        if j >= 4 and not aligned:
            mode = 'target'
        models, path, _, _, imports, _, extended = gp['simulate'](
            data, canonical if aligned else raw, mode, 14 if j < 4 else 8, extra)
        if j in (4, 8) and aligned:
            gh_first = gp['views']('gh', data[4], imports)
            for w in WORDS:
                if data[2][w] > 2:
                    models[0][w] = gh_first[w]
            # Every word now has at least four own observations.
            models[1] = gp['views']('gh', extended, imports)
        paths.append(path)
        costs.append(sum(len(wire(['gm-linear-1', [[w, raw[s, w]]]])) for s, w in imports))
        plans.extend(gp['predict'](m, data[-1]) for m in models)
    for drop in sorted(imports):
        other = {k: v for k, v in imports.items() if k != drop}
        posts.append(gp['predict'](gp['views']('gh', extended, other), data[-1]))
    plans.append(gp['predict'](gp['views']('target', data[4], {}), data[-1]))
    return ([seed, world, list(data[2].values()), accepted, paths, costs, gp['masks'](data, plans)],
            plans, posts)


def reconstruct():
    rows, plans, posts, summary = [], [], [], {}
    for seed in range(22512, 22640):
        data = gp['materials'](seed)
        extra = {w: [x for x in range(512) if x not in data[0][w]][:12] for w in WORDS}
        markets = {k: gp['market'](seed, k, data)[0] for k in ('aligned', 'independent')}
        for world in WORLDS:
            original = markets['independent' if world == 'conflict' else 'aligned']
            row, answers, after = trial(seed, world, data, original, extra)
            rows.append(row)
            plans.append(answers)
            posts.append(after)
    for world in WORLDS:
        group = [r for r in rows if r[1] == world]
        out = dict(recovered=[sum(r[3][i] for r in group) for i in range(2)])
        for k, stage in enumerate(('purchase', 'later')):
            cases = list(zip(*(r[6][k:18:2] for r in group)))
            triples = [[int(v[6:], 16).bit_count() for v in m] for m in cases]
            singles = [sum(int(v[:6], 16).bit_count() for v in m) for m in cases]
            gap = [sum(((int(v[:6], 16) >> (6*r[2].index(0))) & 63).bit_count()
                       for r, v in zip(group, m)) for m in cases]
            diffs = {a: gh['diff']([x-y for x, y in zip(triples[-1], base)])
                     for a, base in zip(ARMS, triples[:-1])}
            out[stage] = dict(triples=list(map(sum, triples)), singles=singles, gap=gap, diffs=diffs,
                              passed=all(d > 0 and w > l for d, w, l, *_ in list(diffs.values())[:5]))
        summary[world] = out
    return dict(schema='vw-gt-1', arms=ARMS, budget=14, costs=dict(each_donor=792, prior=14, later=16),
                probes=[0]*4+[6]*5, fields=['seed', 'world', 'counts', 'accepted', 'moves', 'bytes', 'masks'],
                rows=rows, summary=summary, replay=digest(wire(plans)),
                isolated=digest(wire([p[16:18] for p in plans])), removed=digest(wire(posts)),
                passed=all(summary[w]['purchase']['passed'] for w in ('permuted', 'conflict')))


def verify():
    raw = Path(__file__).with_name('alignment11gt.json').read_bytes()
    if raw != wire(reconstruct())+b'\n' or digest(raw) != PIN:
        raise ValueError('inconsistent GT evidence')
    print('GT: all feature alignments, costs, individual applications and removals agree')


if __name__ == '__main__':
    verify()
