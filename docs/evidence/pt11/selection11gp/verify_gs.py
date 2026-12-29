"""Recompute both GS estimators, FT decisions and live application sets without NumPy."""
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).resolve().parent
go = runpy.run_path(str(HERE.parent/'social11gf'/'verify_go.py'))
gg = go['gg']
WORDS, ACTIONS, wire, digest = go['WORDS'], go['ACTIONS'], go['wire'], go['digest']
rnd, dot, norm = go['rnd'], go['dot'], go['norm']
WORLDS = ('shared', 'conflict', 'independent', 'absent')
ARMS = ('local', 'same', 'teach', 'no_check', 'equal', 'team', 'gap', 'chosen', 'later', 'withdrawn')
PIN = '4d024d084c06e70ea02bdba60c470c3ba9715b6d98f275056e112d92e32df9f8'
U = 1000000


def values(head, lessons):
    return tuple(gg['score'](head, lessons, w) for w in WORDS)


def workshop(seed, world, head, demand=None, cache=None):
    if demand is None:
        demand = tuple(Random(f'gk-need-{seed}').sample([1, 1, 2, 4], 4))
    order = Random(f'gk-gap-{seed}').sample(WORDS, 4)[1:]*2
    initial = [gg['lesson'](seed, 'both', w, j//3) for j, w in enumerate(order)]
    local = values(head, initial)
    offers = []
    bad = Random(f'go-bad-{seed}').choice(WORDS)
    learned = {} if cache is None else cache
    if world != 'absent':
        for s in range(100000+3*seed, 100003+3*seed):
            v = []
            for w in WORDS:
                owner = s if world == 'independent' else seed
                main = Random(f'gg2-need-{owner}-{w}').randrange(2) ^ (world == 'conflict' and w == bad)
                if (s, w, main) not in learned:
                    learned[s, w, main] = go['teach'](head, s, w, main)
                v.append(learned[s, w, main])
            offers.append(tuple(v))
    return (local, tuple(order.count(w) for w in WORDS), tuple(offers), tuple(demand)), initial


def offer(state, i):
    return rnd(sum(r[i] for r in state[2]), len(state[2]) or 1)


def action(state, i):
    v = offer(state, i)
    return ACTIONS[int(v < 0 if v else state[0][i] >= 0)]


def inputs(state, i, shown=None):
    local, counts, offers, _ = state
    foreign = [offer(state, k) for k in range(4)]
    v, f = local[i], foreign[i]
    other = [local[k]*foreign[k] for k in range(4) if k != i]
    concordance = sum(x > 0 for x in other)-sum(x < 0 for x in other)
    votes = sum(a[i] > 0 for a in offers)-sum(a[i] < 0 for a in offers)
    magnitude = rnd(abs(f), 10000)
    own = rnd(abs(v), 10000)
    different = bool(f) and (v < 0) != (f < 0)
    x = [100, 100*(not counts[i]), 100*(not v), own, magnitude, 30*abs(votes),
         30*concordance, 100*(not offers), 100*different, own*different, magnitude*different,
         magnitude*(not counts[i])]
    if shown is not None:
        x.extend(100*(k == shown) for k in range(6))
    return x


def observation(seed, state, i, offset):
    word = WORDS[i]
    a = ACTIONS.index(action(state, i)) ^ offset
    result = gg['outcomes'](seed, word, state[1][i]+offset, 'both', False)
    return word, ACTIONS[a], result[a][1]


def allow(state, i, r, current, model):
    f = offer(state, i)
    return f and (f < 0) != (current < 0) and rnd(dot(inputs(state, i, r), model['gate']), 100) > 0


def fit(head):
    model, counts = {}, {}
    for first, names in ((30576, ('gate',)), (30768, ('one', 'teach', 'import', 'check'))):
        data = {k: [] for k in names}
        for seed in range(first, first+192):
            cache = {}
            for world in WORLDS:
                state, base = workshop(seed, world, head, cache=cache)
                for i, w in enumerate(WORDS):
                    own, f = state[0][i], offer(state, i)
                    pair = [observation(seed, state, i, j) for j in (0, 1)]
                    a = gg['score'](head, base+pair[:1], w)
                    b = gg['score'](head, base+pair, w)
                    r = pair[0][2]
                    inputs_i = inputs(state, i)
                    candidates = {}
                    if 'gate' in names:
                        if f and (a < 0) != (f < 0):
                            candidates['gate'] = (a, f)
                            inputs_i = inputs(state, i, r)
                    else:
                        candidates.update(one=(own, a), teach=(own, b))
                        if f:
                            if (own < 0) != (f < 0):
                                candidates['import'] = (own, f)
                            candidates['check'] = (own, f if allow(state, i, r, a, model) else a)
                    rng = Random(f'gs-target-{seed}-{w}')
                    for j in (0, 1):
                        paid = rng.randrange(2)
                        result = gg['outcomes'](seed, w, j, 'both', True)[paid][1]
                        for name, (old, new) in candidates.items():
                            change = (new < 0)-(old < 0)
                            y = change*(2*paid-1)*(2*result-2)
                            data[name].append((inputs_i, y))
        model.update({k: gg['solve'](rows, 100, 16) for k, rows in data.items()})
        counts.update({k: len(v) for k, v in data.items()})
    return model, counts


def quotes(state, model):
    result = [('skip', -1, None, 0, 0)]
    for i, size in enumerate(state[3]):
        x = inputs(state, i)
        for kind, cost in (('one', 1), ('teach', 2), ('import', 1), ('check', 2)):
            if (kind == 'import' and not x[8]) or (kind == 'check' and not offer(state, i)):
                continue
            query = None if kind == 'import' else action(state, i)
            result.append((kind, i, query, cost, size*rnd(dot(model[kind], x), 100)))
    return result


def best(state, model, limit=2, exclude=()):
    return min((p for p in quotes(state, model) if p[3] <= limit and p[0] not in exclude),
               key=lambda p: (-p[4], p[3]))


def step(seed, state, initial, head, model, plan):
    kind, i = plan[:2]
    n = {'one': 1, 'teach': 2, 'check': 1}.get(kind, 0)
    lessons = [observation(seed, state, i, j) for j in range(n)]
    result = list(values(head, list(initial)+lessons))
    adopted = None
    if kind == 'import' or (kind == 'check' and allow(state, i, lessons[0][2], result[i], model)):
        adopted = i
        result[i] = offer(state, i)
    return tuple(result), adopted, lessons


def evaluate(seed, demand, plans):
    order = [w for w, n in zip(WORDS, demand) for _ in range(n)]
    results = [gg['outcomes'](seed, w, order[:i].count(w), 'both', True) for i, w in enumerate(order)]
    totals = []
    for plan in plans:
        positions = {(j, a, i) for j, a in enumerate(plan) for i in range(results[j][a][0])}
        if not totals:
            old = positions
        changes = sum(x != y for x, y in zip(plan, plans[0], strict=True))
        totals.append([sum(a*2**j for j, a in enumerate(plan)), len(positions), changes,
                       len(positions-old), len(old-positions)])
    return totals


def controls(state):
    own, counts, offers, _ = state
    if not offers:
        return [own]*3
    total = list(map(sum, zip(*(norm(v) for v in offers), strict=True)))
    equal = [u+d for u, d in zip(norm(own), total)]
    gap = [a if n else b for a, b, n in zip(own, total, counts)]
    team = [rnd(u, 4) for u in norm(own)]
    for v in offers:
        confidence = rnd(U*max(0, dot(own, v))**2, dot(own, own)*dot(v, v) or 1)
        for i, x in enumerate(norm(v)):
            team[i] += rnd(x*confidence, U)
    return [equal, team, gap]


def trial(seed, world, state, initial, head, model):
    p = best(state, model)
    other = best(state, model, exclude=('check',))
    focus = max(range(4), key=lambda k: Fraction(state[3][k], U+abs(state[0][k])))
    choices = [(('skip', 'one', 'teach')[p[3]], focus), ('teach', focus), other, p]
    results = [step(seed, state, initial, head, model, z) for z in choices]
    paid = len({(z[1], k) for z, result in zip(choices, results) for k in range(len(result[2]))})
    choice, adopted, lessons = results[-1]
    later = [gg['lesson'](seed, 'both', w, state[1][i]+2) for i, w in enumerate(WORDS)]
    personal = values(head, initial+lessons+later)
    retained = [offer(state, i) if i == adopted else a for i, a in enumerate(personal)]
    vectors = [state[0], *(r[0] for r in results[:3]), *controls(state), choice, retained, personal]
    plans = [[int(v[i] < 0) for i, n in enumerate(state[3]) for _ in range(n)] for v in vectors]
    fields = [p[0], p[1], p[3], adopted, [x[2] for x in lessons], other[0], other[3], paid]
    return [seed, world, state[3], fields, evaluate(seed, state[3], plans)], plans


def reconstruct():
    head = gg['fit']()
    model, counts = fit(head)
    rows, plans = [], []
    for seed in range(30960, 31088):
        cache = {}
        for world in WORLDS:
            state, initial = workshop(seed, world, head, cache=cache)
            row, decisions = trial(seed, world, state, initial, head, model)
            rows.append(row)
            plans.extend(decisions)
    summary = {}
    for world in (*WORLDS, 'all'):
        selected = [r for r in rows if world == 'all' or r[1] == world]
        stats = {}
        for j, name in enumerate(ARMS):
            paired = [0]*128
            for seed, _, _, _, totals in selected:
                paired[seed-30960] += totals[7][1]-totals[j][1]
            stats[name] = [sum(r[-1][j][1] for r in selected), sum(paired), sum(v > 0 for v in paired),
                           sum(v < 0 for v in paired), min(paired), max(paired)]
        summary[world] = stats
    ok = all(summary['all'][k][1] > 0 and summary['all'][k][2] > summary['all'][k][3] for k in ARMS[:4])
    return dict(schema='vw-gs-1', gg2=gg['PIN'], model=model, samples=counts, arms=ARMS,
                replay=digest(plans), isolated=digest(plans[7::10]), rows=rows,
                fields=['choices', 'right', 'changed', 'gained', 'dropped'],
                summary=summary, passed=ok and min(summary[w]['local'][1] for w in WORLDS) >= 0)


def verify():
    raw = Path(__file__).with_name('inquiry11gs.json').read_bytes()
    if raw != wire(reconstruct())+b'\n' or sha256(raw).hexdigest() != PIN:
        raise ValueError('inconsistent GS evidence')
    print('GS: paid calibration, 40960 choices, use sets and withdrawals agree')


if __name__ == '__main__':
    verify()
