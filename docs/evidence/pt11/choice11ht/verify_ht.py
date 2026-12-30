"""Reconstruct every HT forecast and exam from the seeds, without project imports."""
from functools import lru_cache
import json
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).resolve().parent
hl = runpy.run_path(str(HERE.parent/'transfer11gz/verify_hl.py'))
g, gp, gh, f, W, X, wire, digest = (hl[k] for k in ('g', 'gp', 'gh', 'f', 'W', 'X', 'wire', 'digest'))
ARMS = 'gp2 local grid grid_hl wide wide_hl short inverse project mean without_project learned'.split()
WORLDS = ('stable', 'abrupt', 'gradual')
U = 10**6
dot, label, rnd = f['dot'], gh['label'], gh['nearest']
SPACES = (X, hl['ROWS'])
POS = (g['sign_mask'], hl['match'])
FULL = tuple((1 << len(rows))-1 for rows in SPACES)


def bits(bool_values):
    return sum(1 << i for i, value in enumerate(bool_values) if value)


# Weight-free restarts use popcounts of the positive and negative directions.
COLUMNS = [[(bits(r[k] > 0 for r in rows), bits(r[k] < 0 for r in rows))
            for k in range(9)] for rows in SPACES]


@lru_cache(maxsize=16384)
def winners(space, obs):
    """Add error bits for every direction in parallel, then minimize lexicographically."""
    full = FULL[space]
    possible = full
    errors = []
    for i, answer in obs:
        wrong = POS[space](i) ^ (0 if answer else full)
        possible &= ~wrong
        errors.append(wrong)
    if possible:
        return possible, 0
    planes = [0]*len(obs).bit_length()
    for carry in errors:
        k = 0
        while carry:
            carry, planes[k] = carry & planes[k], carry ^ planes[k]
            k += 1
    possible, count = full, 0
    for plane in reversed(planes):
        count *= 2
        if possible & ~plane:
            possible &= ~plane
        else:
            count += 1
    return possible, count


@lru_cache(maxsize=8192)
def local_row(space, mask):
    return tuple((mask & plus).bit_count()-(mask & minus).bit_count()
                 for plus, minus in COLUMNS[space])


@lru_cache(maxsize=8192)
def weighted(space, obs, sources):
    mask, cost = winners(space, obs)
    values = (hl['combined'] if space else g['prior'])(sources)[0]
    ids = []
    while mask:
        i = mask.bit_length()-1
        ids.append(i)
        mask -= 1 << i
    row = tuple(sum(SPACES[space][i][k]*values[i] for i in ids) for k in range(9))
    return row, sum(values[i] for i in ids), cost


def estimate(space, prefix, late, sources):
    """Compare likelihoods exactly. The total prior mass cancels in every score."""
    row, mass, misses = weighted(space, prefix+late, sources)
    best = 7*len(late)*mass*len(SPACES[space])
    best_mask = 0
    for start in range(len(late)):
        _, prior, errors = weighted(space, prefix+late[:start], sources)
        mask, more = winners(space, late[start:])
        score = prior*mask.bit_count()
        if score << (5*misses) > best << (5*(errors+more)):
            best, misses, best_mask = score, errors+more, mask
    return row, local_row(space, best_mask) if best_mask else row, bool(best_mask)


def update(prior, votes, answer):
    paid = [mass*(1+2*int(v == answer)) for mass, v in zip(prior, votes, strict=True)]
    total = sum(paid)
    return tuple(rnd(U*(31*len(paid)*m+total), 32*len(paid)*total) for m in paid)


def mix(rows, weights):
    return tuple(dot(column, weights) for column in zip(*rows, strict=True))


def _course(initial, sources, contacts, beta, callback=None):
    """Contacts hold (input index, target bit). No label is used before its forecast."""
    own = tuple(sum(X[i][k]*(-1)**bit for i, bit in initial) for k in range(9))
    offered = {(s, W[0]): row for s, row in zip('AB', sources, strict=True)}
    masses, control = (1,)*9, (1,)*8
    trace = []
    for j in range(len(contacts)+1):
        extra = contacts[:j]
        count = len(initial)+j
        matrix = f['matrices']({W[0]: own}, {W[0]: count}, offered)[W[0]]
        current = tuple(dot(v, beta) for v in matrix)
        if not j:
            inverse = tuple(-z for z in current)
            project = tuple(gh['norm'](current))
        small, small_hl, cut = estimate(0, initial, extra, sources)
        wide, wide_hl, reset = estimate(1, initial, extra, sources)
        short = local_row(1, winners(1, (initial+extra)[-4:])[0])
        panel = (current, own, small, small_hl, wide, wide_hl, short, inverse, project)
        normalized = [gh['norm'](r) for r in panel]
        action = mix(normalized, masses)
        if j == len(contacts):
            restarts = (7,)+(3,)*cut+(5,)*reset
            restart = sum(masses[k] for k in restarts)*2 > sum(masses)
            summary = [trace, masses, sum(1 << k for k in restarts), restart]
            return summary, (*panel, mix(normalized, (1,)*9), mix(normalized[:-1], control), action)
        x = X[contacts[j][0]]
        if callback is not None:
            callback(tuple(panel), x)
        votes = [label(row, x) for row in panel]
        chosen = label(action, x)
        success = (chosen == contacts[j][1])
        trace.append(bits((*votes, chosen, success)))
        answer = chosen if success else 1-chosen
        masses = update(masses, votes, answer)
        control = update(control, votes[:-1], answer)
        signed = tuple((-1)**answer*z for z in x)
        own = tuple(a+b for a, b in zip(own, signed, strict=True))
        gap = max(0, U//8-dot(project, signed))
        project = tuple(a+rnd(gap*b, 9) for a, b in zip(project, signed, strict=True))


_shared_course = lru_cache(maxsize=32)(_course)


def course(initial, sources, contacts, beta, callback=None):
    """Reuse identical histories only when no external forecasts are requested."""
    if callback is not None:
        return _course(initial, sources, contacts, beta, callback)
    return _shared_course(initial, sources, contacts, beta)


def prepare(seed, family):
    data = gp['materials'](seed)
    data[1].update(hl['rules'](seed, family, 0))
    log, offers = g['info'](seed, 'aligned', data)
    initial = g['more'](data, g['teach'](data, log, offers, 'margin')[0])
    sources = {w: tuple(offers[s, w] for s in 'AB') for w in W}
    rare = min(W, key=data[3].get)
    visits = {}
    for w in W:
        indices = g['spare'](data[0], w)
        Random(f'ht-{seed}-{w}').shuffle(indices)
        visits[w] = indices[:4 if w == rare else 12]
    return data, initial, sources, visits, rare


def lessons(start, end, indices, world):
    result = []
    n = len(indices)
    for k, i in enumerate(indices, 1):
        if world == 'gradual':
            score = (n-k)*dot(start, X[i])+k*dot(end, X[i])
        else:
            score = dot(start if k <= n//3 else end, X[i])
        result.append((i, int(score < 0)))
    return tuple(result)


def trial(seed, family, world, prep, beta, redraws):
    data, initial, sources, visits, rare = prep
    selected = [] if world == 'stable' else Random(f'ht-turn-{seed}').sample(W, 2)
    final = dict(data[1])
    logs, models = [], [{} for _ in ARMS]
    for w in W:
        if w in selected:
            if world == 'abrupt':
                final[w] = tuple(-z for z in data[1][w])
            else:
                phase = 1
                while final[w] == data[1][w]:
                    final[w] = hl['rules'](seed, family, phase)[w]
                    if final[w] == data[1][w]:
                        redraws.append((seed, family, w, phase))
                    phase += 1
        contacts = lessons(data[1][w], final[w], visits[w], world)
        log, panel = course(initial[w], sources[w], contacts, beta)
        logs.append(log)
        for model, weights in zip(models, panel, strict=True):
            model[w] = weights
    goals = gp['predict'](final, data[-1])
    plans = [gp['predict'](model, data[-1]) for model in models]
    masks = [format(bits(a == b for a, b in zip(values, goals, strict=True)), '024x')
             for values in plans]
    size = len(wire(['gm-linear-1', sorted(models[-1].items())]))
    record = [seed, family, world, W.index(rare), bits(w in selected for w in W), logs, masks, size]
    return record, plans


def coefficients():
    raw = (g['OLD']/'fusion11gp2.json').read_bytes()
    if digest(raw) != g['BASE']:
        raise ValueError('changed GP2 coefficients')
    return tuple(json.loads(raw)['weights'])


def verify(raw):
    saved = json.loads(raw)
    if len(saved['rows']) != 576:
        raise ValueError('wrong HT trial count')
    beta = coefficients()
    rows, checks, redraws = [], [], []
    for family in ('nonuniform', 'sparse'):
        predictions = []
        for seed in range(25056, 25152):
            prep = prepare(seed, family)
            for world in WORLDS:
                record, plans = trial(seed, family, world, prep, beta, redraws)
                if wire(saved['rows'][len(rows)]) != wire(record):
                    raise ValueError(f'wrong HT record {seed} {family} {world}')
                rows.append(record)
                predictions.append(plans)
        checks.append(digest(wire(predictions)))
    if redraws != [(25110, 'sparse', 'einsatz', 1)]:
        raise ValueError('unexpected rejected change')
    expected = dict(schema='vw-choice-1', published=0, base=g['BASE'], arms=ARMS, checks=checks, rows=rows)
    if wire(expected)+b'\n' != raw:
        raise ValueError('inconsistent HT replay, metadata or encoding')


if __name__ == '__main__':
    verify((HERE/'ht.json').read_bytes())
    print('PT11HT OK · 576 Versuche, 23040 Entscheidungen, 12 Wege')
