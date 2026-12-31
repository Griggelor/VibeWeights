"""Reconstruct all HZ observations, then enumerate purchases instead of solving a DP.

Only scalar reference maths from the previous independent HU verifier are reused.
The project, training code, purchase implementation and sensors are not imported.
"""
from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path
from random import Random
import runpy

here = Path(__file__).parent
math = runpy.run_path(str(here.parent/'choice11ht'/'verify_hu.py'))
wire, vector, dot, packets, gp2, fit, train, teach = (
    math[k] for k in ('wire', 'vector', 'dot', 'packets', 'gp2', 'FIT', 'learn', 'instruction'))
words = ('wartung', 'betrieb', 'diagnose', 'einsatz')
names = 'ABCDXY'
moves = ('-', 'X', 'Y', 'XY', 'YX', 'direct', 'flat', 'reject_XY', 'reject_YX', 'double')
width = (0, 1, 1, 2, 2, 4, 6, 2, 2, 2)
groups = ('', 'X', 'Y', 'XY', 'YX', 'ABCD', 'ABCDXY', 'XY', 'YX', 'XY')


def digest(value):
    return sha256(wire(value)).hexdigest()


def encode(plan):
    return ''.join(map(str, plan))


def world(seed):
    change = Random(f'hq-switch-{seed}').choice(words)
    rank = Random(f'hm-focus-{seed}').sample(words, 4)
    demand = Random(f'gp-demand-{seed}').sample([12, 16, 20, 24], 4)
    start = Random(f'gp-counts-{seed}').sample([0, 2, 4, 8], 4)
    examples = {w: list(map(vector, Random(f'gp-input-{seed}-{w}').sample(range(512), 468))) for w in words}
    target = {w: vector(Random(f'gh-rule-{seed}-{w}').randrange(512)) for w in words}
    body = {(s, w): (0,)*9 for s in 'ABCDXYR' for w in words}
    for i, w in enumerate(words):
        body['R', w] = train((0,)*9, teach(examples[w][396:396+start[i]], target[w]))
    for t in (0, 1):
        if t:
            target[change] = tuple(-x for x in target[change])
        votes, price, totals = {}, 0, {}
        for j, s in enumerate('ABCD'):
            rng = Random(f'ha-frame-{seed}-{s}-{t}')
            axes = [a*rng.choice((-1, 1)) for a in rng.sample(range(1, 10), 9)]
            for w in words:
                rule = target[w] if (rank.index(w)-j-t) % 4 < 2 else vector(
                    Random(f'hm-other-{seed}-{j}-{w}').randrange(512))
                first = 96*t+24*j
                row = train(body[s, w], teach(examples[w][first:first+24], rule), 4**t)
                body[s, w] = row
                raw = [row[abs(k)-1]*(1 if k > 0 else -1) for k in axes]
                price += len(packets({w: raw}))
        for i, w in enumerate(words):
            for s, offset in (('X', 292+12*t), ('Y', 298+12*t), ('R', 322 if t else 192)):
                batch = teach(examples[w][offset:offset+6], target[w])
                votes[s, w] = batch
                body[s, w] = train(body[s, w], batch)
                totals[s, w] = (6+start[i]+8*t) if s == 'R' else (6+6*t)

        def pupil(s):
            rows = sorted((w, body[s, w]) for w in words)
            counts = sorted((w, totals[s, w]) for w in words)
            records = [(w, x, y) for w in words for x, y in votes[s, w]]
            return *(('local', 'own') if s == 'R' else (s, s)), rows, counts, records

        roots = [(s, sorted((w, body[s, w]) for w in words)) for s in 'ABCD']
        size = len(wire(['hu-1', pupil('R'), roots, [pupil('X'), pupil('Y')]]))

        def solve(plan, removed=''):
            weights, routes, count = {}, [], 0
            for i, (w, m) in enumerate(zip(words, plan, strict=True)):
                def accepts(s, v):
                    return sum((dot(v, x) < 0) == (y < 0) for x, y in votes[s, w]) >= 4
                used, rows = set(), []
                for s in groups[m]:
                    if s in removed:
                        continue
                    keys = set()
                    if s in 'XY' and m != 6:
                        keys = {k for k in ('ABC' if s == 'X' else 'BCD')
                                if k not in removed and accepts(s, body[k, w])}
                        if keys & used and m in (7, 8):
                            continue
                        if m != 9:
                            keys -= used
                    v = body[s, w]
                    if keys:
                        v = gp2(v, totals[s, w], tuple(body[k, w] for k in sorted(keys)))
                    count += 1
                    if accepts('R', v):
                        rows.append(v)
                        used.update(keys)
                        routes.append((i, names.index(s), sum(1 << names.index(k) for k in keys | {s})))
                weights[w] = gp2(body['R', w], totals['R', w], tuple(rows))
            return weights, routes, count*75

        def outcome(model):
            return [sum(int((dot(model[w], x) < 0) == (y < 0))
                        -int((dot(body['R', w], x) < 0) == (y < 0))
                        for x, y in teach(examples[w][198:200], target[w])) for w in words]

        first = 438 if t else 338
        pool = {w: iter(examples[w][first:first+30]) for w in words}
        exams = [(w, next(pool[w])) for w in words for _ in range(6)]
        exams += [(w, next(pool[w])) for i, skip in enumerate(words)
                  for _ in range(24-demand[i]) for w in words if w != skip]

        def predict(model):
            return [int(dot(model[w], x) < 0) for w, x in exams]

        yield ([price, size], demand, [totals['R', w] for w in words], solve, outcome, predict,
               predict(target), words.index(change))
        for w in words:
            body['R', w] = train(body['R', w], teach(examples[w][198:200], target[w]))


@lru_cache(maxsize=8)
def feasible(n, pair):
    return [(plan, -sum(width[x] for x in plan)) for plan in product(
        (0, 3, 4) if pair else range(7), repeat=4) if sum(width[x] for x in plan) <= n]


def decide(data, stats, n, pair=False, previous=None):
    _, demand, counts = data[:3]
    scores = []
    for i in range(4):
        row = []
        for m in range(7):
            values = stats.get((counts[i] >= 10, m), [])
            points = 1000*sum(values)//(len(values)+4)
            if previous and m and previous[0][i] == m:
                points += previous[1][i]*250
            row.append(demand[i]*points)
        scores.append(row)
    return max((sum(scores[i][m] for i, m in enumerate(p)), cost, p)
               for p, cost in feasible(n, pair))[2]


def learning():
    records, stats = [], {}
    for seed in range(29296, 29360):
        costs, _, counts, solve, outcome, *_ = next(world(seed))
        options = ('3412', '5400', '6000', '5300')[seed % 4]
        plan = list(map(int, Random(f'hz-pilot-{seed}').sample(options, 4)))
        model, _, size = solve(plan)
        gain = outcome(model)
        records.append([seed, encode(plan), gain, costs, size])
        for i, m in enumerate(plan):
            if m:
                stats.setdefault((counts[i] >= 10, m), []).append(gain[i])
    return records, stats


def evaluate(seed, stats):
    stage = ('hz', 'ic', 'ig', 'ik')[(seed-29360)//48]
    n = (8 if seed % 2 else 3) if stage == 'ik' else 6
    scenes = world(seed)
    data = next(scenes)
    previous = []
    if stage == 'ik':
        old = decide(data, stats, 6)
        model, _, size = data[3](old)
        gain = data[4](model)
        previous = [encode(old), gain, data[0], size]
        data = next(scenes)
    costs, demand, _, solve, _, predict, goals, change = data
    order = sorted(range(4), key=demand.__getitem__, reverse=True)

    def allocate(choices):
        free, result = n, [0]*4
        for i in order:
            k = choices[i]
            if width[k] <= free:
                result[i] = k
                free -= width[k]
        return result

    plans = [allocate([m]*4) for m in range(10)]
    best = decide(data, stats, n)
    plans += [decide(data, stats, n, pair=True), [{3: 4, 4: 3}.get(k, k) for k in best], best]
    if previous:
        plans += [allocate(old), decide(data, stats, n, previous=(old, gain))]
    plans.append([6]*4)
    models = [solve(p) for p in plans]
    cuts, changes = '', []
    if stage == 'ig':
        cuts = ''.join(Random(f'hz-revoke-{seed}').sample(names, 6))
        before = models[12][0]
        for j in range(1, 7):
            # Removed senders are absent from the outset. No stateful undo here.
            result = solve(best, cuts[:j])
            changes.append(int(before != result[0]))
            models.append(result)
            before = result[0]
    forecasts = [predict(m[0]) for m in models]
    masks = []
    for predictions in forecasts:
        correct = [a == b for a, b in zip(goals, predictions, strict=True)]
        singles = sum(1 << i for i in range(24) if correct[i])
        triples = sum(1 << i for i in range(24) if all(correct[24+3*i:27+3*i]))
        masks.append(f'{singles:06x}{triples:06x}')
    row = [seed, stage, n, change, costs, previous, list(map(encode, plans)),
           [m[2] for m in models], [len(packets(m[0])) for m in models], cuts, changes,
           digest([m[1] for m in models]), masks]
    return row, forecasts


def summary(rows):
    stage, n = rows[0][1:3]
    arms = [*moves, 'order', 'flip', 'learn']
    if stage == 'ik':
        arms += ['keep', 'update']
    arms.append('full')
    winner = {'hz': 3, 'ic': 12, 'ig': 12, 'ik': 14}[stage]
    singles, triples, stable, sizes, diffs = [], [], [], [], {}
    for j in range(len(rows[0][7])):
        sizes.append(sum(r[7][j] for r in rows))
        singles.append(sum(int(r[-1][j][:6], 16).bit_count() for r in rows))
        if stage == 'ik':
            stable.append(sum((int(r[-1][j][:6], 16) & ~(63 << (6*r[3]))).bit_count() for r in rows))
        totals = [int(r[-1][j][6:], 16) for r in rows]
        triples.append(sum(t.bit_count() for t in totals))
        if j != winner and j < len(arms):
            gains, losses, changes = 0, 0, []
            for r, other in zip(rows, totals, strict=True):
                main = int(r[-1][winner][6:], 16)
                changes.append(main.bit_count()-other.bit_count())
                gains += (main & ~other).bit_count()
                losses += (other & ~main).bit_count()
            diffs[arms[j]] = [gains-losses, sum(x > 0 for x in changes), sum(x < 0 for x in changes),
                              gains, losses, min(changes), max(changes)]
    ok = all(diff[0] > 0 and diff[1] > diff[2] for key, diff in diffs.items() if key != 'full')
    changed = [sum(r[10][i] for r in rows) for i in range(len(rows[0][10]))]
    return dict(arms=arms, main=arms[winner], starts=len(rows), limit=n*75, singles=singles,
                triples=triples, stable=stable, bytes=sizes, diff=diffs, advantage=ok,
                changed=changed, max_head=max(max(r[8]) for r in rows))


def verify(raw):
    pilot, stats = learning()
    results = [evaluate(seed, stats) for seed in range(29360, 29552)]
    rows, answers = zip(*results, strict=True)
    reports = {key: summary([r for r in rows if r[1]+str(r[2]) == key])
               for key in ('hz6', 'ic6', 'ig6', 'ik3', 'ik8')}
    expected = dict(schema='vw-hz-1', unit=75, words=words, actions=moves, fit=fit, pilot=pilot,
                    lessons=dict(prior=14, upstream_per_period=384, probes_per_period=24,
                                 relay_per_period=48, receiver_per_period=24, feedback_pilot_or_first_ik=8),
                    fields=['seed', 'stage', 'slots', 'change', 'host_bytes', 'previous', 'plans',
                            'bytes', 'head_bytes', 'cuts', 'changed', 'routes', 'masks'],
                    rows=rows, replay=digest(answers), summary=reports)
    if raw != wire(expected)+b'\n':
        raise ValueError('HZ evidence disagrees with independent replay')


if __name__ == '__main__':
    verify(here.joinpath('hz.json').read_bytes())
    print('PT11HZ, IC, IG, IK OK · 64 Lernstarts, 192 Prüfstarts, 288 Entzüge')
