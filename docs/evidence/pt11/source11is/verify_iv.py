"""Scalar IV audit, no project imports. HZ reconstructs the world and GP2 votes.
Use direct target signs, set cardinalities and enumeration instead of the planner.
"""
from pathlib import Path
from random import Random
import runpy

here = Path(__file__).parent
hz = runpy.run_path(str(here.parent/'effort11hy'/'verify_hz.py'))
words, wire, digest, dot, vector, encode, packets, world, decide = (
    hz[k] for k in ('words', 'wire', 'digest', 'dot', 'vector', 'encode', 'packets', 'world', 'decide'))
arms = (*hz['moves'], 'order', 'ic_flip', 'ic', 'historical', 'local_peers', 'pooled',
        'reverse', 'unfiltered', 'iv')


def outcomes(seed, solve, plan):
    model, _, size = solve(plan)
    own = solve((0,)*4)[0]
    hits = [set(), set()]
    single, joint, held = [[0]*4 for _ in range(3)]
    solved = [0, 0]
    for i, w in enumerate(words):
        rule = vector(Random(f'gh-rule-{seed}-{w}').randrange(512))
        slots = Random(f'gp-input-{seed}-{w}').sample(range(512), 468)
        for t, item in enumerate(slots[198:200]):
            x = vector(item)
            for k, body in enumerate((model, own)):
                if (dot(body[w], x) < 0) == (dot(rule, x) < 0):
                    hits[t].add((i, k))
    for pairs in hits:
        a, b = [{j for j, k in pairs if k == key} for key in (0, 1)]
        for i in range(4):
            step = int(i in a)-int(i in b)
            single[i] += step
            for group, totals in [(a, joint), (b, held)]:
                n = len(group-{i})
                totals[i] += step*n*(n-1)//2
        for k, group in enumerate((a, b)):
            solved[k] += {4: 4, 3: 1}.get(len(group), 0)
    return single, joint, held, solved, size


def fit(starts):
    pilot, stats = [], [hz['learning']()[1], {}, {}, {}, {}]
    for seed in starts:
        costs, _, counts, solve, *_ = next(world(seed))
        choices = ('3412', '5400', '6000', '5300')[seed % 4]
        plan = list(map(int, Random(f'hz-pilot-{seed}').sample(choices, 4)))
        s, j, h, passed, size = outcomes(seed, solve, plan)
        pilot.append([seed, encode(plan), s, j, h, passed, costs, size])
        for i, action in enumerate(plan):
            if action:
                for k, delta in enumerate((s, j, h, j), 1):
                    stats[k].setdefault((k != 4 and counts[i] > 8, action), []).append(delta[i])
    return pilot, stats


def select(data, table, n, past=None, *, pooled=False, shift=0, mix=False):
    _, demand, counts = data[:3]
    scores = []
    for i in range(4):
        row = []
        for action in range(7):
            values = table.get((not pooled and counts[i] > 8+shift, action), ())
            base = 1000*sum(values)//(3*len(values)+12)
            if past and action == past[0][i]:
                base += 250*past[1][i]//3
            row.append(base*demand[i])
        scores.append(row)
    def types(p):
        return sorted(3 if v == 4 else v for v in p)
    return max((sum(row[a] for row, a in zip(scores, p, strict=True)), price, p)
               for p, price in hz['feasible'](n, False) if not mix or types(p) == types(past[0]))[2]


def evaluate(seed, stats, stage, n):
    old, ic, iv, alone, pooled = stats
    stream = world(seed)
    data = next(stream)
    previous, past = [], None
    follow = stage in ('relative', 'confirm')
    if stage == 'switch' or follow:
        start, start_ic = select(data, iv, 6), decide(data, ic, 6)
        _, joint, _, _, size = outcomes(seed, data[3], start)
        single, *_, cost = outcomes(seed, data[3], start_ic)
        previous = [data[0], [encode(start), encode(start_ic)], [size, cost], joint, single]
        past = start, joint
        data = next(stream)
    costs, demand, _, solve, _, predict, goals, change = data
    def fixed(action):
        free, result = n, [0]*4
        for i in sorted(range(4), key=demand.__getitem__, reverse=True):
            if free >= hz['width'][action]:
                result[i] = action
                free -= hz['width'][action]
        return result
    def reverse(plan):
        return [{3: 4, 4: 3}.get(a, a) for a in plan]
    baseline = decide(data, ic, n)
    chosen = select(data, iv, n, past, shift=8 if follow else 0)
    plans = [fixed(a) for a in range(10)]
    plans += [decide(data, ic, n, True), reverse(baseline), baseline, decide(data, old, n),
              select(data, alone, n), select(data, pooled, n, pooled=True), reverse(chosen),
              [9 if a in (3, 4) else a for a in chosen], chosen]
    if past:
        plans += [select(data, iv, n), start, decide(data, ic, n, previous=(start_ic, single))]
    if follow:
        plans += [select(data, iv, n, past),
                  select(data, iv, n, (start, [min(0, v) for v in joint]), shift=8),
                  select(data, iv, n, past, shift=8, mix=True)]
    plans.append((6,)*4)
    results = [solve(p) for p in plans]
    cuts, changes = '', []
    if stage == 'switch':
        cuts = ''.join(Random(f'iv-cut-{seed}').sample('ABCDXY', 6))
        before = results[18][0]
        for j in range(1, 7):
            results.append(solve(chosen, cuts[:j]))
            changes.append(int(before != results[-1][0]))
            before = results[-1][0]
    forecasts = [predict(m[0]) for m in results]
    masks = []
    for answers in forecasts:
        correct = [a == b for a, b in zip(goals, answers, strict=True)]
        singles = sum(1 << i for i in range(24) if correct[i])
        triples = sum(1 << i for i in range(24) if all(correct[24+3*i:27+3*i]))
        masks.append(f'{singles:06x}{triples:06x}')
    row = [seed, stage, n, change, demand.index(12), costs, previous, list(map(encode, plans)),
           [v[2] for v in results], [len(packets(v[0])) for v in results], cuts, changes,
           digest([v[1] for v in results]), sum(2**i for i, v in enumerate(results)
                                              if v[0] != results[18][0]), masks]
    return row, forecasts


def summary(rows):
    stage, n = rows[0][1:3]
    names = list(arms)
    if rows[0][6]:
        names.extend(('frozen', 'keep', 'ik'))
    if stage in ('relative', 'confirm'):
        names.extend(('original', 'negative', 'mix'))
    names.append('full')
    single, rare, stable, sizes, triples, diff = [], [], [], [], [], {}
    for j in range(len(rows[0][8])):
        sizes.append(sum(r[8][j] for r in rows))
        singles = [int(r[-1][j][:6], 16) for r in rows]
        single.append(sum(v.bit_count() for v in singles))
        def scoped(index):
            return sum(((v >> (r[index]*6)) & 63).bit_count() for v, r in zip(singles, rows, strict=True))
        rare.append(scoped(4))
        if rows[0][6]:
            stable.append(single[-1]-scoped(3))
        scores = [int(r[-1][j][6:], 16) for r in rows]
        triples.append(sum(v.bit_count() for v in scores))
        if j != 18 and j < len(names):
            gains, losses, wins, defeats, new, different = [0]*6
            for r, v in zip(rows, scores, strict=True):
                main = int(r[-1][18][6:], 16)
                wins += main.bit_count() > v.bit_count()
                defeats += main.bit_count() < v.bit_count()
                gains += (main & ~v).bit_count()
                losses += (v & ~main).bit_count()
                new += r[7][j] != r[7][18]
                different += bool(r[13] & (1 << j))
            diff[names[j]] = [gains-losses, wins, defeats, gains, losses, new, different]
    changed = [sum(r[11][k] for r in rows) for k in range(len(rows[0][10]))]
    success = all(d[0] > 0 and d[1] > d[2] for k, d in diff.items() if k != 'full')
    return dict(arms=names, starts=len(rows), limit=n*75, singles=single, rare=rare,
                stable=stable, bytes=sizes, triples=triples, diff=diff, changed=changed,
                advantage=success, max_head=max(max(r[9]) for r in rows))


def verify(raw):
    pilot, stats = fit(range(29552, 29808))
    rows, answers = [], []
    for k, stage in enumerate(('main', 'limits', 'switch', 'repeat', 'relative', 'confirm')):
        for seed in range(29808+128*k, 29936+128*k):
            for n in ((3, 8) if stage == 'limits' else (6,)):
                row, forecasts = evaluate(seed, stats, stage, n)
                rows.append(row)
                answers.append(forecasts)
    summaries = {key: summary([r for r in rows if r[1]+str(r[2]) == key]) for key in
                 ('main6', 'limits3', 'limits8', 'switch6', 'repeat6', 'relative6', 'confirm6')}
    fields = ('seed', 'stage', 'slots', 'change', 'rare', 'host_bytes', 'previous', 'plans',
              'bytes', 'head_bytes', 'cuts', 'changed', 'routes', 'different', 'masks')
    fees = dict(prior=14, upstream_per_period=384, probes_per_period=24, relay_per_period=48,
                receiver_per_period=24, feedback_pilot_or_first_switch=8)
    expected = dict(schema='vw-iv-1', unit=75, words=words, actions=hz['moves'], fit=hz['fit'],
                    lessons=fees, pilot=pilot, fields=fields, rows=rows, replay=digest(answers),
                    summary=summaries)
    if raw != wire(expected)+b'\n':
        raise ValueError('IV evidence differs from independent replay')


if __name__ == '__main__':
    verify(here.joinpath('iv.json').read_bytes())
    print('PT11IV OK · 256 Lernstarts, 768 Prüfstarts, 896 Vergleiche, 768 Entzüge')
