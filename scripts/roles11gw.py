"""Renew four GP contracts after each round of paid blind trials."""
from random import Random
from secrets import token_urlsafe
import sys

from vibeweights import fused11gm as gm
from vibeweights.alignment11gt import Frame, infer, questions, hybrid
from vibeweights.probe11gp import Move, Workshop
from vibeweights.roles11gw import Roles, advance
from vibeweights.specialists11gh import Expert, Team, dot, pin, wire

if __package__:
    from . import alignment11gt as gt
else:
    import alignment11gt as gt

gp, lab, gh, WORDS = gt.gp, gt.lab, gt.gh, gt.WORDS
STARTS = range(22640, 22768)
WORLDS = ('stable', 'turn', 'double')
ARMS = ('local', 'all_gt', 'all_gh', 'free', 'current', 'sum', 'concentrated', 'selected')
SOURCES = tuple('ABCD')
BUDGET = 42


def materials(seed):
    slots = {w: Random(f'gw-input-{seed}-{w}').sample(range(512), 441) for w in WORDS}
    truth = {w: gh.target(seed, w) for w in WORDS}
    order = Random(f'gw-focus-{seed}').sample(WORDS, 4)
    rare = Random(f'gw-rare-{seed}').choice(WORDS)
    other = {s: {w: gh.pattern(Random(f'gw-other-{seed}-{s}-{w}').randrange(512))
                 for w in WORDS} for s in SOURCES}
    return slots, truth, order, rare, other


def inputs(data, t):
    slots, truth, _, rare, _ = data
    # Training 0..287, blind trials 288..311, own 312..344,
    # further lessons 345..356 and disjoint new applications 357..440.
    start = 357+28*t
    pools = {w: iter(slots[w][start:start+28]) for w in WORDS}
    tasks = [(w, gh.pattern(next(pools[w]))) for w in WORDS for _ in range(6)]
    for skip in WORDS:
        for _ in range(18 if skip == rare else 2):
            tasks.extend((w, gh.pattern(next(pools[w]))) for w in WORDS if w != skip)
    return tuple(tasks)


def empty(s):
    return Expert.build(s, s, dict.fromkeys(WORDS, (0,)*9))


def evolve(seed, world, data, lines, t):
    if world not in WORLDS or type(t) is not int or t not in range(3):
        raise ValueError('unknown world or period')
    slots, truth, order, _, other = data
    owners = list(range(4))
    if t and world == 'turn':
        owners = [(i+t) % 4 for i in owners]
    if t and world == 'double':
        owners[1] = 0
    roles = tuple(owners[order.index(w)] for w in WORDS)
    updated = []
    for i, expert in enumerate(lines):
        rules = {w: truth[w] if i == owner else other[expert.source][w]
                 for w, owner in zip(WORDS, roles, strict=True)}
        lessons = gh.paid(f'gw-line-{seed}-{i}-{t}', WORDS, rules, slots, 96*t+24*i, 24)
        updated.append(advance(expert, lessons, t))
    return tuple(updated), roles


def market(seed, t, lines):
    rng = Random(f'gw-frame-{seed}-{t}')
    axes = tuple(j*rng.choice((-1, 1)) for j in rng.sample(range(1, 10), 9))
    frame = Frame(axes)
    paid = tuple((x, frame.forward(x)) for x in questions(9))
    mapping = infer(paid)
    gh.require(mapping == frame and len(paid) == 6, 'unresolved sensor alignment')
    packets = {(e.source, w): gm.Head.build({w: frame.forward(v)}).pack()
               for e in lines for w, v in e.weights}
    return gt.Market(packets, mapping)


def blind(lines, data, t, allocation):
    slots, truth = data[:2]
    feedback = []
    for w, amounts in zip(WORDS, allocation, strict=True):
        indices = iter(slots[w][288+8*t:296+8*t])
        row = []
        for n, line in zip(amounts, lines, strict=True):
            cases = [gh.pattern(next(indices)) for _ in range(n)]
            actions = [int(line.score(w, x) < 0) for x in cases]
            row.append(tuple(action == int(dot(truth[w], x) < 0)
                             for action, x in zip(actions, cases, strict=True)))
        gh.require(next(indices, None) is None, 'unspent exploration')
        feedback.append(tuple(row))
    return tuple(feedback)


def teach(seed, data, t, size):
    slots, truth = data[:2]
    order = tuple(WORDS[(j+t) % 4] for j in range(size))
    return tuple(item for w in WORDS if w in order for item in
                 gh.paid(f'gw-own-{seed}-{t}-{w}', (w,), truth, slots, 312+11*t, order.count(w)))


def reset(local, counts, mode, offers):
    return Workshop.start(token_urlsafe(24), local, dict(counts), offers, mode)


def buy(state, chosen, market):
    size = 0
    for s, w in chosen:
        raw = market[s, w]
        state = gp.apply(state, Move('import', w, s), raw)
        size += len(market.packets[s, w])
    return state, size


def cuts(after, base, chosen, market, later):
    saved = Workshop.restore(after.pack(), pin(after.pack()))
    own = Team.build(base.owner, (), base.local).learn(later).local
    gh.require(own == saved.local, 'own lesson loss')
    heads = []
    for key in chosen:
        state = saved.withdraw(*key)
        fresh = reset(own, saved.counts, 'uniform', tuple(market.packets))
        expected, _ = buy(fresh, [k for k in chosen if k != key], market)
        head = state.head()
        gh.require(expected.deliveries == state.deliveries and expected.head() == head, 'damaged row')
        heads.append(head)
    return heads


def period(seed, data, t, lines, prior, roles):
    offers = market(seed, t, lines)
    later = gh.paid(f'gw-later-{seed}-{t}', WORDS, data[1], data[0], 345+4*t, 4)
    schedules = [roles['selected'].trials(), roles['concentrated'].trials(True)]
    evidence = [blind(lines, data, t, schedule) for schedule in schedules]
    packed = [format(gh.mask(v for row in matrix for paid in row for v in paid), '08x') for matrix in evidence]
    paths, heads, sizes, dropped = [], [], [], []
    for arm in ARMS:
        local, counts = prior[arm]
        mode = 'gh' if arm == 'all_gh' else 'uniform'
        base = reset(local, counts, mode, () if arm == 'local' else tuple(offers.packets))
        state, size = base, 0
        if arm == 'local':
            state = gp.teach(state, teach(seed, data, t, 42))
            extra = 0
        elif arm in ('all_gh', 'all_gt'):
            state, size = buy(state, tuple(offers.packets), offers)
            state = gp.teach(state, teach(seed, data, t, 20))
            extra = 6
        else:
            focused = arm == 'concentrated'
            memory = arm if arm in ('current', 'sum') else 'decay'
            roles[arm] = roles[arm].update(evidence[int(focused)], memory, focused)
            plan = roles[arm].allocation(arm == 'free')
            paths.append(''.join(map(str, plan)))
            chosen = tuple((SOURCES[j], w) for j, w in zip(plan, WORDS, strict=True))
            state, size = buy(state, chosen, offers)
            extra = 6+sum(len(group) for row in evidence[int(focused)] for group in row)
        gh.require(sum(state.costs)+extra == BUDGET, 'wrong price')
        sizes.append(size)
        head = hybrid(state) if arm == 'all_gt' else state.head()
        heads.append(head)
        if arm == 'selected':
            saved = Workshop.restore(state.pack(), pin(state.pack()))
            after = gp.teach(saved, later)
            dropped = cuts(after, base, chosen, offers, later)
            heads.append(after.head())
            prior[arm] = after.local, after.counts
        else:
            learned = Team.build(state.owner, (), state.local).learn(later).local
            prior[arm] = learned, tuple((w, n+4) for w, n in state.counts)
    return heads, dropped, [packed, paths, sizes]


def summary(rows):
    results = {}
    for world in WORLDS:
        group = [r for r in rows if r[1] == world]
        starts = sorted(set(r[0] for r in group))
        index = {(r[0], r[2]): r for r in group}
        if len(index) != len(group) or set(index) != {(s, t) for s in starts for t in range(3)}:
            raise ValueError('unpaired periods')
        def count(row, rare=False):
            if rare:
                i = 6*row[3]
                return [((int(v[:6], 16) >> i) & 63).bit_count() for v in row[8]]
            return [int(v[6:], 16).bit_count() for v in row[8]]
        periods = [list(map(sum, zip(*(count(index[s, t]) for s in starts), strict=True))) for t in range(3)]
        late = [list(map(sum, zip(count(index[s, 1]), count(index[s, 2]), strict=True))) for s in starts]
        rare = list(map(sum, zip(*(count(r, True) for r in group if r[2]), strict=True)))
        diff = {arm: gh.diff([v[-2]-v[j] for v in late]) for j, arm in enumerate(ARMS[:-1])}
        results[world] = dict(triples=periods, rare=rare, diffs=diff,
                              passed=rare[-2] >= rare[-3] and all(d > 0 and w > l for d, w, l, *_ in diff.values()))
    return results


def run(starts=STARTS):
    gh.validate(starts, STARTS)
    rows, jobs, plans, checks, expected, groups = [], [], [], [], [], []
    for seed in starts:
        data = materials(seed)
        for world in WORLDS:
            lines = tuple(empty(s) for s in SOURCES)
            prior = {a: (empty('own'), dict.fromkeys(WORDS, 0)) for a in ARMS}
            roles = {a: Roles.begin(WORDS, SOURCES) for a in ARMS[3:]}
            for t in range(3):
                lines, owners = evolve(seed, world, data, lines, t)
                tasks = inputs(data, t)
                heads, dropped, record = period(seed, data, t, lines, prior, roles)
                jobs.append(lab.job(heads, tasks))
                plans.append([h.solve(tasks) for h in heads])
                checks.append(lab.job(dropped, tasks))
                expected.append([h.solve(tasks) for h in dropped])
                groups.append(lab.job(heads[-2:], tasks))
                rows.append([seed, world, t, WORDS.index(data[3]), ''.join(map(str, owners)), *record])
    answers, digest = lab.restart(jobs)
    alone, separated = lab.restart(groups)
    after, removed = lab.restart(checks)
    gh.require(wire(answers) == wire(plans) and wire(alone) == wire([v[-2:] for v in plans])
               and wire(after) == wire(expected), 'changed result after restart')
    for row, (_, tasks), choices in zip(rows, jobs, answers, strict=True):
        truth = {w: gh.target(row[0], w) for w in WORDS}
        goals = [int(dot(truth[w], x) < 0) for w, x in tasks]
        row.append(gp.scores(goals, choices))
    results = summary(rows)
    return dict(schema='vw-gw-1', arms=ARMS, budget=BUDGET, costs=dict(each_donor=96, later=16),
                fields=['seed', 'world', 'period', 'rare', 'focus', 'trials', 'allocation', 'bytes', 'masks'],
                rows=rows, summary=results, replay=digest, isolated=separated, removed=removed,
                passed=all(results[w]['passed'] for w in ('stable', 'turn')))


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('usage: roles11gw.py')
    print(wire(run()).decode())
