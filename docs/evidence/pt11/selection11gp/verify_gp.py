"""Reconstruct GP from seeds using the independent GH arithmetic only."""
from fractions import Fraction
from itertools import chain
from pathlib import Path
from random import Random
import runpy

gh = runpy.run_path(str(Path(__file__).resolve().parents[1]/'social11gf/verify_gh.py'))
WORDS, wire, digest, label = (gh[k] for k in ('WORDS', 'wire', 'digest', 'label'))
WORLDS = ('aligned', 'independent', 'shared', 'limited')
ARMS = ('start', 'round', 'target', 'matched', 'uniform', 'gh', 'gap', 'once', 'selected')
PIN = 'b0e285f5cb6771583e522146264900648d2e6d2515996ae914a12387f51d6d0d'


def signed(seed, rules, data, i):
    focus = Random(f'gm-skills-{seed}-{i}').sample(WORDS, 4)
    output = {}
    for w in WORDS:
        pool = data[w][198*i:198*(i+1)]
        local = gh['learn'](pool[192:], rules[w])
        members = []
        for j in range(6):
            if w in (focus[j % 4], focus[(j+1) % 4]):
                direction = rules[w]
            else:
                direction = gh['x'](Random(f'gm-other-{seed}-{i}-{j}-{w}').randrange(512))
            members.append(gh['learn'](pool[j*32:j*32+32], direction))
        output[w] = tuple(gh['route'](local, members, range(6)))
    return output


def materials(seed):
    slots = {w: Random(f'gp-input-{seed}-{w}').sample(range(512), 468) for w in WORDS}
    truth = {w: gh['target'](seed, w) for w in WORDS}
    counts = dict(zip(WORDS, Random(f'gp-counts-{seed}').sample([0, 2, 4, 8], 4)))
    demand = dict(zip(WORDS, Random(f'gp-demand-{seed}').sample([12, 16, 20, 24], 4)))
    local = {w: gh['learn'](slots[w][396:396+n], truth[w]) for w, n in counts.items()}
    later = {w: gh['learn'](slots[w][434:438], truth[w]) for w in WORDS}
    tasks = [(w, gh['x'](i)) for w in WORDS for i in slots[w][438:444]]
    next_item = {w: iter(slots[w][444:468]) for w in WORDS}
    for skip in WORDS:
        for i in range(24-demand[skip]):
            for word in WORDS:
                if word != skip:
                    tasks.append((word, gh['x'](next(next_item[word]))))
    return slots, truth, counts, demand, local, later, tasks


def market(seed, world, data):
    slots, truth, counts = data[:3]
    rows, bad = {}, set()
    for i, source in enumerate('AB'):
        rules = truth.copy()
        if world in ('shared', 'independent'):
            j = i if world == 'independent' else 0
            key = Random(f'gp-flip-{seed}-{j}').choice(WORDS)
            bad.add((source, key))
            rules[key] = [-v for v in truth[key]]
        for k, row in signed(seed, rules, slots, i).items():
            if world != 'limited' or (source == 'A' and counts[k]):
                rows[source, k] = row
    return rows, bad


def preferred(mode, demand, count, examined, options, time):
    # Derive the priority order without a move object or host-side state.
    if mode == 'round':
        return 'teach', min(count, key=lambda w: (count[w], w)), ''
    if mode in ('uniform', 'gap', 'gh'):
        allowed = [(s, w) for s, w in options if not count[w] or mode != 'gap']
        if allowed:
            s, w = min(allowed, key=lambda key: (-demand[key[1]], key))
            return 'import', w, s
    word = min(count, key=lambda w: (-Fraction(demand[w], 5+count[w]), w))
    value = Fraction(demand[word], 5+count[word])
    result = ('teach', word, '')
    if mode == 'selected' and value <= Fraction(max(demand.values()), 12):
        value = Fraction(max(demand.values()), 12)
        result = ('pass', '', '')
    if mode in ('selected', 'once'):
        for s, w in sorted(options):
            log = examined.get((s, w), ())
            if sum(log) > 0:
                offer = Fraction(demand[w]*sum(log), len(log)+2)
                kind = 'import'
            elif time > 1 and sum(log) == 0 and (not log or mode != 'once'):
                offer = Fraction(demand[w], 4+4*len(log))
                kind = 'check'
            else:
                continue
            if offer > value:
                result, value = (kind, w, s), offer
    return result


def estimate(mode, own, imports, w):
    rows = [(k, v, tally) for k, (v, tally) in imports.items() if k[1] == w]
    if mode == 'gh':
        return gh['route'](own[w], [v for k, v, log in rows], range(len(rows)))
    combined = gh['norm'](own[w])
    for key, v, log in rows:
        gain = 1000000
        if mode in ('selected', 'once'):
            gain = gh['nearest'](2000000*sum(log), len(log)+2) + 2*gh['trust'](own[w], v)
        for i, val in enumerate(gh['norm'](v)):
            combined[i] += gh['nearest'](gain*val, 1000000)
    return combined


def views(mode, own, imports):
    return {w: estimate(mode, own, imports, w) for w in WORDS}


def simulate(data, rows, mode, budget, extra=None):
    slots, truth, initial, demand, prior, later, tasks = data
    counts, own, imports, checks = initial.copy(), prior.copy(), {}, {}
    log, gains, size, before = [], [], 0, None
    for t in range(budget):
        kind, w, s = preferred(mode, demand, counts, checks, rows.keys()-imports.keys(), budget-t)
        if kind == 'pass':
            log.append(20)
            continue
        j = WORDS.index(w)
        current = estimate(mode, own, imports, w)
        if kind == 'import':
            if before is None:
                before = views(mode, own, imports)
            imports[s, w] = rows[s, w], checks.get((s, w), ())
            size += len(wire(['gm-linear-1', [[w, rows[s, w]]]]))
            log.append(12+4*(s == 'B')+j)
        else:
            pool = slots[w][404+3*t:407+3*t] if t < 10 else extra[w][3*(t-10):3*(t-9)]
            def uncertainty(index):
                return abs(sum(a*b for a, b in zip(gh['x'](index), current)))
            x = gh['x'](min(pool, key=uncertainty))
            y = label(x, truth[w])
            if kind == 'check':
                gain = (label(x, rows[s, w]) == y) - (label(x, current) == y)
                gains.append(gain)
                checks.setdefault((s, w), []).append(gain)
                log.append(4+4*(s == 'B')+j)
                continue
            own[w] = [a+(-1)**y*b for a, b in zip(own[w], x)]
            counts[w] += 1
            log.append(j)
        checks = {k: history for k, history in checks.items() if k[1] != w}
    final = views(mode, own, imports)
    extended = {w: [x+y for x, y in zip(own[w], later[w])] for w in WORDS}
    return [final, views(mode, extended, imports)], bytes(log).hex(), size, before or final, imports, gains, extended


def predict(head, tasks):
    return [label(x, head[w]) for w, x in tasks]


def masks(data, plans):
    goals = predict(data[1], data[-1])
    output = []
    for plan in plans:
        good = [i == j for i, j in zip(plan, goals, strict=True)]
        singles = gh['bits'](good[:24])
        complete = gh['bits'](all(group) for group in zip(good[24::3], good[25::3], good[26::3]))
        output.append(format(singles, '06x')+format(complete, '06x'))
    return output


def trial(seed, world, data):
    rows, bad = market(seed, world, data)
    selected = simulate(data, rows, 'selected', 10)
    used = sum(k != 20 for k in bytes.fromhex(selected[1]))
    options = [simulate(data, rows, arm, {'start': 0, 'matched': used}.get(arm, 10)) for arm in ARMS[:-1]]
    options.append(selected)
    heads = list(chain.from_iterable(r[0] for r in options))+[selected[3]]
    plans = [predict(h, data[-1]) for h in heads]
    posts = []
    for removed in sorted(selected[4]):
        other = {k: v for k, v in selected[4].items() if k != removed}
        posts.append(predict(views('selected', selected[6], other), data[-1]))
    row = [seed, world, list(data[2].values()), list(data[3].values()), [r[1] for r in options],
           [r[2] for r in options], selected[5], len(selected[4].keys() & bad), masks(data, plans)]
    return row, plans, posts


def reconstruct():
    rows, plans, posts, summary = [], [], [], {}
    for seed in range(22384, 22512):
        data = materials(seed)
        for world in WORLDS:
            row, answers, after = trial(seed, world, data)
            rows.append(row)
            plans.append(answers)
            posts.append(after)
    for world in WORLDS:
        group = [r for r in rows if r[1] == world]
        actions = [v for row in group for v in bytes.fromhex(row[4][-1])]
        counts = [sum(a <= x < b for x in actions) for a, b in ((4, 12), (0, 4), (12, 20), (20, 21))]
        summary[world] = dict(payments=counts, bad=sum(r[7] for r in group))
        for t, key in enumerate(('purchase', 'later')):
            cases = list(zip(*(r[8][t:18:2] for r in group)))
            triples = [[int(v[6:], 16).bit_count() for v in m] for m in cases]
            singles = [sum(int(v[:6], 16).bit_count() for v in m) for m in cases]
            diffs = {a: gh['diff']([x-y for x, y in zip(triples[-1], base)])
                     for a, base in zip(ARMS, triples[:-1])}
            summary[world][key] = dict(triples=list(map(sum, triples)), singles=singles, diffs=diffs,
                                        passed=all(min(d, w-l) > 0 for d, w, l, *_ in diffs.values()))
    return dict(schema='vw-gp-1', arms=ARMS, budget=10, costs=dict(each_donor=792, prior=14, later=16),
                fields=['seed', 'world', 'counts', 'demand', 'moves', 'bytes', 'checks', 'bad', 'masks'],
                rows=rows, summary=summary, replay=digest(wire(plans)),
                isolated=digest(wire([p[16:18] for p in plans])), removed=digest(wire(posts)),
                passed=all(v['purchase']['passed'] for v in summary.values()))


def verify():
    raw = Path(__file__).with_name('probe11gp.json').read_bytes()
    if raw != wire(reconstruct())+b'\n' or digest(raw) != PIN:
        raise ValueError('inconsistent GP evidence')
    print('GP: 512 recipients, paid decisions, individual uses and removals agree')


if __name__ == '__main__':
    verify()
