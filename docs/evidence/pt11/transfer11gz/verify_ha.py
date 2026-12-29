"""Reconstruct all seven settings using standard-library arithmetic and GP seeds."""
from itertools import permutations
import json
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/'selection11gp'
gp = runpy.run_path(str(OLD/'verify_gp.py'))
gh, words, wire, digest = (gp[k] for k in ('gh', 'WORDS', 'wire', 'digest'))
rnd, norm, dotlabel = gh['nearest'], gh['norm'], gp['label']
raw = (OLD/'fusion11gp2.json').read_bytes()
if digest(raw) != 'cc4ef8ed39f85f700d0e4477b5f1f17333c94a786b885b506392b38357e56b22':
    raise ValueError('different GP2 training reference')
fit, shift = (json.loads(raw)[k] for k in ('weights', 'rotated'))
cases = {'ha': ('aligned', 'independent'), 'he': ('holes',), 'hi': ('fault',),
         'hm': ('single', 'overlap'), 'hq': ('switch',)}
arms = {k: ['local', 'target', *v.split(), 'mean', 'gh', 'shift', 'selected']
        for k, v in zip(cases, ['raw', 'reject', 'omit repeat', 'rigid free all', 'keep all'], strict=True)}
prices = dict(ha=28, he=28, hi=28, hm=56, hq=56)


def exposures(seed, world, data, old=None):
    ranking = Random(f'hm-focus-{seed}').sample(words, 4)
    t = int(old is not None)
    vectors = {}
    for j, s in enumerate('ABCD'):
        for w in words:
            i = ranking.index(w)
            qualified = [(i-t) % 4]
            if world != 'single':
                qualified.append((i-t-1) % 4)
            rule = data[1][w] if j in qualified else gh['x'](
                Random(f'hm-other-{seed}-{j}-{w}').randrange(512))
            start = (4*t+j)*24
            row = gh['learn'](data[0][w][start:start+24], rule)
            vectors[s, w] = row if not t else tuple(a+4*b for a, b in zip(old[s, w], row))
    return vectors


def responses(seed, stage, world, rows, mode='selected'):
    # Compute everything in sender order first. Independent distance calculation
    # determines the number of extra questions needed for the bad column.
    n = 4 if stage in ('first', 'hm', 'hq') else 2
    victim = Random(f'hi-victim-{seed}').choice('AB') if world == 'fault' else ''
    result, trace, size = {}, [], 0
    for s in 'ABCD'[:n]:
        rng = Random(f'ha-frame-{seed}-{s}-{int(stage == "hq")}')
        axis = [j*rng.choice((-1, 1)) for j in rng.sample(range(1, 10), 9)]
        absent = rng.sample(range(9), {'holes': 3, 'fault': 2}.get(world, 0))
        order = [0 if i in absent else a for i, a in enumerate(axis)]
        count, known = 6, order.copy()
        if s == victim:
            bad = rng.randrange(6)
            i = rng.choice([i for i in range(9) if i not in absent])

            def signature(a):
                idx = abs(a)-1
                column = [1]+[2*int(bool(idx & (1 << bit)))-1 for bit in range(4)]
                column.append((-1)**idx.bit_count())
                return column if a > 0 else [-b for b in column]
            damaged = signature(order[i])
            damaged[bad] *= -1
            options = sorted(abs(a) for j in absent+[i] for a in (axis[j], -axis[j])
                             if sum(x != y for x, y in zip(damaged, signature(a))) == 1)
            if mode == 'omit':
                known[i] = 0
            elif mode == 'repeat':
                count += 6
            else:
                count += 1+int(len(options) == 3 and abs(axis[i]) != options[0])
        if mode == 'raw':
            count = 0
        trace.append([count, known])
        if mode == 'reject':
            continue
        for w in words:
            original = rows[s, w]
            sent = [(1 if a > 0 else -1)*original[abs(a)-1] if a else 0 for a in order]
            size += len(wire(['gm-linear-1', [[w, sent]]]))
            result[s, w] = sent if mode == 'raw' else [
                a if i in map(abs, known) else 0 for i, a in enumerate(original, 1)]
    return result, trace, size


def teach(data, stage, prior, amount, targeted):
    own, counts = prior
    copy, counts = {w: list(v) for w, v in own.items()}, counts.copy()
    samples = {w: [] for w in words}
    for t in range(amount):
        w = gp['preferred']('target', data[3], counts, [], [], 1)[1] if targeted else words[t % 4]
        seq = data[0][w]
        if stage == 'first':
            seq = seq[192:288]
        elif stage in ('hm', 'hq'):
            seq = seq[322:396]+seq[404:434]
        else:
            seq = seq[404:434]+[i for i in range(512) if i not in seq]
        j = len(samples[w])
        if targeted:
            v = norm(copy[w])
            idx = min(seq[3*j:3*j+3], key=lambda k: abs(sum(x*y for x, y in zip(gh['x'](k), v))))
        else:
            idx = seq[j]
        sample = gh['x'](idx)
        label = dotlabel(sample, data[1][w])
        copy[w] = [a+b*(-1)**label for a, b in zip(copy[w], sample)]
        counts[w] += 1
        samples[w].append((sample, label))
    before = copy, counts, samples
    start = 288 if stage == 'first' else 434
    later = {w: data[0][w][start:start+4] for w in words}
    after = {w: [a+b for a, b in zip(copy[w], gh['learn'](later[w], data[1][w]))] for w in words}
    paid = {w: samples[w]+[(gh['x'](i), dotlabel(gh['x'](i), data[1][w])) for i in later[w]] for w in words}
    return before, (after, {w: n+4 for w, n in counts.items()}, paid)


def cos(a, b):
    return gh['trust'](a, b)-gh['trust'](a, [-x for x in b])


def mixture(local, count, donors, beta):
    if not donors:
        return local
    n, unit = len(donors), 10**6
    own, support = norm(local), rnd(count*unit, count+4)
    signal = [cos(local, row) for row in donors]
    shared = rnd(sum(signal), n)
    features = [[z*unit, z*support, z*shared]+[0]*7 for z in own]
    for j, (v, score) in enumerate(zip(donors, signal)):
        pair = rnd(sum(cos(v, other) for i, other in enumerate(donors) if i != j), max(1, n-1))
        factors = (unit, support, unit*int(not count), score, abs(score), pair, rnd(score*pair, unit))
        for col, value in zip(features, norm(v)):
            for k, scalar in enumerate(factors, start=3):
                col[k] += scalar*value
    return [sum(weight*rnd(x, 10**9*(1 if i < 3 else n)) for i, (x, weight) in enumerate(zip(col, beta)))
            for col in features]


def compile_view(stage, arm, learned, bought):
    own, counts, examples = learned
    active = set(bought)
    if stage in ('first', 'hm', 'hq') and arm in ('keep', 'selected', 'free', 'rigid'):
        wins = {(s, w): sum(dotlabel(x, v) == label for x, label in examples[w])
                for (s, w), v in bought.items()}
        if arm == 'rigid':
            plan = max(permutations('ABCD'), key=lambda p: sum(wins[key] for key in zip(p, words)))
            active = set(zip(plan, words))
        elif arm == 'free':
            active = {(max('ABCD', key=lambda s: wins[s, w]), w) for w in words}
        else:
            active = {key for key, n in wins.items() if n > len(examples[key[1]])/2}
    mask = sum(1 << (4*'ABCD'.index(s)+words.index(w)) for s, w in active)
    if arm in ('gh', 'mean', 'target', 'local'):
        return gp['views'](arm, own, {key: (v, ()) for key, v in bought.items()}), mask
    head = {w: mixture(own[w], counts[w], [bought[k] for k in sorted(active) if k[1] == w],
                       shift if arm == 'shift' else fit) for w in words}
    return head, mask


def case(seed, stage, world):
    data = gp['materials'](seed)
    initial = data[4], data[2]
    prior, prelude, changed = {}, [], -1
    old = {}
    if stage == 'hq':
        old = exposures(seed, 'overlap', data)
        first, survey, size = responses(seed, 'first', 'overlap', old)
        for arm in ('local', 'target', 'selected'):
            lessons = teach(data, 'first', initial, 16 if arm == 'selected' else 56, arm == 'target')[1]
            prior[arm] = lessons[:2]
        head, mask = compile_view('first', 'selected', lessons, first)
        prelude = [[[0, 0, 56, 0], [0, 0, 56, 0], [24, 16, 16, size]], survey, mask,
                   digest(wire(['gm-linear-1', sorted(head.items())]))]
        w = Random(f'hq-switch-{seed}').choice(words)
        changed = words.index(w)
        data[1][w] = tuple(-x for x in data[1][w])
        rows = exposures(seed, world, data, old)
    elif stage == 'hm':
        rows = exposures(seed, world, data)
    else:
        rows = gp['market'](seed, world if stage == 'ha' else 'aligned', data)[0]
    bought, trace, size = responses(seed, stage, world, rows)
    costs, roles, plans, posts = [], [], [], []
    trained = {}
    for arm in arms[stage]:
        if arm in ('local', 'target', 'keep'):
            materials, paid, length = old if arm == 'keep' else {}, [], 0
            cost = [0, 0, prices[stage], 0]
        else:
            if arm in ('raw', 'reject', 'omit', 'repeat'):
                materials, paid, length = responses(seed, stage, world, rows, arm)
            else:
                materials, paid, length = bought, trace, size
            probes = sum(v[0] for v in paid)
            cost = [probes, len(materials), prices[stage]-probes-len(materials), length]
        costs.append(cost)
        task = arm if arm in ('local', 'target') else 'selected'
        key = task, cost[2]
        if key not in trained:
            trained[key] = teach(data, stage, prior.get(task, initial), cost[2], arm == 'target')
        for learned in trained[key]:
            head, chosen = compile_view(stage, arm, learned, materials)
            if arm in ('keep', 'selected', 'free', 'rigid'):
                roles.append(chosen)
            plans.append(gp['predict'](head, data[-1]))
    if stage == 'hq':
        for drop in sorted(bought)+list('ABCD'):
            rest = {k: v for k, v in bought.items() if k != drop and k[0] != drop}
            head = compile_view(stage, 'selected', learned, rest)[0]
            posts.append(gp['predict'](head, data[-1]))
    gap = list(data[2].values()).index(0)
    return [seed, stage, world, gap, changed, trace, costs, roles, prelude, gp['masks'](data, plans)], plans, posts


def evaluate(stage, rows):
    n = len(arms[stage])
    out = {'costs': [[sum(r[6][i][j] for r in rows) for j in range(4)] for i in range(n)]}
    for t, name in enumerate(('purchase', 'later')):
        report = {}
        values = {k: [[] for _ in range(n)] for k in ('singles', 'triples', 'stable', 'gap')}
        for r in rows:
            for i, mask in enumerate(r[9][t::2]):
                singles = int(mask[:6], 16)
                values['singles'][i].append(singles)
                values['triples'][i].append(int(mask[6:], 16))
                values['gap'][i].append((singles >> (6*r[3])) & 63)
                if stage == 'hq':
                    values['stable'][i].append(singles & ~(63 << (6*r[4])))
        for field, scores in values.items():
            if not scores[0]:
                continue
            report[field] = [sum(v.bit_count() for v in arm) for arm in scores]
            if field == 'gap':
                continue
            dif = []
            for other in scores[:-1]:
                new = sum((x ^ (x & y)).bit_count() for x, y in zip(scores[-1], other))
                old = sum((y ^ (x & y)).bit_count() for x, y in zip(scores[-1], other))
                dif.append([new, old])
            report[field+'_gain_loss'] = dif
        diffs = {a: gh['diff']([x.bit_count()-y.bit_count() for x, y in zip(values['triples'][-1], scores)])
                 for a, scores in zip(arms[stage][:-1], values['triples'][:-1])}
        report['diff'] = diffs
        report['passed'] = all(min(v[0], v[1]-v[2]) > 0 for v in diffs.values())
        if stage == 'hi':
            report['passed'] &= out['costs'][-1][0] < out['costs'][3][0]
        if stage in ('hm', 'hq'):
            report['roles'] = [0]*4
            for r in rows:
                matrix = [[(r[7][t-2] >> (4*j+i)) & 1 for i in range(4)] for j in range(4)]
                for col in zip(*matrix):
                    report['roles'][min(2, sum(col))] += 1
                report['roles'][3] += sum(sum(row) >= 2 for row in matrix)
        out[name] = report
    return out


def reconstruct():
    rows, plans, cuts, summary = [], [], [], {}
    for j, (stage, worlds) in enumerate(cases.items()):
        for seed in range(28000+100*j, 28096+100*j):
            for world in worlds:
                row, decisions, removed = case(seed, stage, world)
                rows.append(row)
                plans.append(decisions)
                if removed:
                    cuts.append(removed)
        for world in worlds:
            summary[world] = evaluate(stage, [r for r in rows if r[2] == world])
    return dict(schema='vw-ha-1', arms=arms, budget=prices, fit=fit, shift=shift,
                fields=['seed', 'stage', 'world', 'gap', 'change', 'surveys', 'costs', 'roles', 'prior', 'masks'],
                rows=rows, summary=summary, replay=digest(wire(plans)),
                isolated=digest(wire([panel[-2:] for panel in plans])), removed=digest(wire(cuts)),
                cuts=sum(map(len, cuts)), passed=all(v['later']['passed'] for v in summary.values()))


def verify():
    raw = (HERE/'frames11ha.json').read_bytes()
    if raw != wire(reconstruct())+b'\n':
        raise ValueError('inconsistent HA/HE/HI/HM/HQ evidence')
    print('HA HE HI HM HQ: 672 paired cases, all costs, answers and 1920 withdrawals agree')


if __name__ == '__main__':
    verify()
