"""Recompute the partial-channel follow-up, including exact rational fitting."""
from pathlib import Path
from random import Random
import runpy

here = Path(__file__).parent
ha = runpy.run_path(str(here/'verify_ha.py'))
solve = runpy.run_path(str(here.parent/'social11gf/verify_gg2.py'))['solve']
gp, gh, words, wire, digest, rnd = (ha[k] for k in ('gp', 'gh', 'words', 'wire', 'digest', 'rnd'))
worlds = ('aligned', 'uneven')
arms = ('target', 'mean', 'gh', 'gp2', 'pooled', 'split')


def measurements(seed, world, data):
    weak, thin, bad = [Random(f'he-{tag}-{seed}').choice('AB') for tag in ('weak', 'thin', 'fault')]
    rows, seen, cost, size = {}, [], 12, 0
    for j, s in enumerate('AB'):
        rng = Random(f'he-axis-{seed}-{s}')
        order = [k*rng.choice((-1, 1)) for k in rng.sample(range(1, 10), 9)]
        holes = rng.sample(range(9), 4 if s == thin else 2)
        live = [k for k in range(9) if k not in holes]
        available = {abs(order[k])-1 for k in live}
        seen.append(available)
        if s == bad:
            defect, index = rng.randrange(6), rng.choice(live)
            truth = order[index]

            def code(a):
                i = abs(a)-1
                bits = (1, *(2*((i >> k) & 1)-1 for k in range(4)), (-1)**i.bit_count())
                return [v if a > 0 else -v for v in bits]
            corrupt = code(truth)
            corrupt[defect] *= -1
            candidates = sorted(abs(a) for k in holes+[index] for a in (order[k], -order[k])
                                if sum(v != z for v, z in zip(code(a), corrupt)) == 1)
            while True:
                cost += 1
                mid = len(candidates)//2
                candidates = candidates[:mid] if abs(truth) in candidates[:mid] else candidates[mid:]
                if len(candidates) == 1:
                    break
        rules = {}
        for w in words:
            flip = Random(f'he-flip-{seed}-{w}').sample(range(9), 3) if weak == s and world == 'uneven' else []
            rules[w] = tuple(x*(-1)**(k in flip) for k, x in enumerate(data[1][w]))
        for w, v in gp['signed'](seed, rules, data[0], j).items():
            rows[s, w] = [x if k in available else 0 for k, x in enumerate(v)]
            sent = [(1 if axis > 0 else -1)*rows[s, w][abs(axis)-1] for axis in order]
            size += len(wire(['gm-linear-1', [[w, sent]]]))
    return rows, seen, [cost, 8, 20-cost, size]


def dot(x, y):
    return sum(a*b for a, b in zip(x, y, strict=True))


def design(local, rows, maps, split):
    output = {}
    u = 1000000
    for w in words:
        peers = [rows[s, w] for s in 'AB']
        trust = [ha['cos'](local[w], v) for v in peers]
        agree = ha['cos'](*peers)
        a, b = [gh['norm'](v) for v in peers]
        basis = []
        for i, own in enumerate(gh['norm'](local[w])):
            n = sum(i in m for m in maps) if split else 1
            mass, delta = a[i]+b[i], [a[i]*trust[0], b[i]*trust[1]]
            local_terms = [own*u*int(n == k) for k in range(3)]
            input_terms = [value*int(n == k) for value in (mass*u, sum(delta),
                a[i]*abs(trust[0])+b[i]*abs(trust[1])) for k in (1, 2)]
            basis.append([rnd(v, 10**9) for v in local_terms+input_terms+[agree*mass]])
        output[w] = basis
    return output


def reconstruct():
    samples = [[], []]
    records, answers, summary = [], [], {}
    for seed in (*range(29000, 29064), *range(29100, 29196)):
        data = gp['materials'](seed)
        prior = data[4], data[2]
        testing = seed >= 29100
        if testing:
            baseline = ha['teach'](data, 'hi', prior, 28, True)
        for world in worlds:
            rows, seen, receipt = measurements(seed, world, data)
            learned = ha['teach'](data, 'hi', prior, receipt[2], False)
            panel = []
            for t, state in enumerate(learned):
                designs = [design(state[0], rows, seen, k) for k in (False, True)]
                if not testing:
                    for k, basis in enumerate(designs):
                        for w, x in data[-1][t:24:2]:
                            features = [dot(x, column) for column in zip(*basis[w])]
                            samples[k].append((features, (-1)**gp['label'](data[1][w], x)))
                    continue
                panel.append(ha['compile_view']('hi', 'target', baseline[t], {})[0])
                for method in ('mean', 'gh', 'gp2'):
                    panel.append(ha['compile_view']('hi', method, state, rows)[0])
                panel.extend({w: [dot(v, coefficients) for v in matrix] for w, matrix in basis.items()}
                             for coefficients, basis in zip(weights, designs))
            if testing:
                plans = [gp['predict'](head, data[-1]) for head in panel]
                answers.append(plans)
                records.append([seed, world, receipt, gp['masks'](data, plans)])
        if seed == 29063:
            weights = [solve(group, 1000, 12) for group in samples]
    for world in worlds:
        group = [r[3] for r in records if r[1] == world]
        triples = [[int(v[6:], 16).bit_count() for v in col] for col in zip(*group)]
        singles = [sum(int(v[:6], 16).bit_count() for v in col) for col in zip(*group)]
        diff = {a: gh['diff']([x-y for x, y in zip(triples[-1], base)])
                for a, base in zip(arms[:-1], triples[6:-1])}
        summary[world] = dict(triples=list(map(sum, triples)), singles=singles, diff=diff,
                              passed=all(min(d, w-l) > 0 for d, w, l, *_ in diff.values()))
    return dict(schema='vw-he-1', training=digest(wire(samples)), weights=weights, arms=arms, rows=records,
                replay=digest(wire(answers)), summary=summary, passed=all(v['passed'] for v in summary.values()))


def verify():
    if (here/'calibration11he.json').read_bytes() != wire(reconstruct())+b'\n':
        raise ValueError('inconsistent HE calibration')
    print('HE calibration: both learned fits, 192 cases, payments and responses agree')


if __name__ == '__main__':
    verify()
