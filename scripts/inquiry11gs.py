"""One private FT workshop and one public decision state per recipient."""
from dataclasses import dataclass, field
from fractions import Fraction
from random import Random
import sys

from vibeweights import inquiry11gs as gs
from vibeweights.assess11fa import encode, pin

if __package__:
    from . import cross11go as go
else:
    import cross11go as go

gg, ft, WORDS, ACTIONS = go.gg, go.ft, go.WORDS, go.gg.ACTIONS
WORLDS = (*go.WORLDS, 'absent')
ARMS = ('local', 'same', 'teach', 'no_check', 'equal', 'team', 'gap', 'chosen', 'later', 'withdrawn')
GATE = range(30576, 30768)
TRAIN = range(30768, 30960)
EXAM = range(30960, 31088)


def gg2():
    return go.gk.reference()


def values(head, lessons):
    return tuple(gg.gg.score(head, lessons, w) for w in WORDS)


@dataclass(frozen=True)
class Host:
    source: object
    seed: int
    head: tuple
    initial: tuple
    state: gs.State
    # Only the issuing host holds observations. A comparison arm can carry
    # an opaque receipt, never replacement data or a foreign purchase.
    _issued: dict = field(default_factory=dict, init=False, compare=False, repr=False)


def workshop(copies, seed, world, head, demand=None, *, cache=None):
    if (type(seed) is not int or seed < 0 or world not in WORLDS
            or type(head) is not list or len(head) != 12 or any(type(v) is not int for v in head)):
        raise ValueError('invalid workshop')
    _, start, expected = go.gk.schedule(seed, True)
    source = ft.bind(copies[seed % 2], ['gs', seed])
    initial = tuple(gg.paid(source, seed, 'both', word, i//3, i) for i, word in enumerate(start))
    # Reuse identical donor lessons only within this seed and frozen head.
    shared = {} if cache is None else cache
    offers = []
    if world != 'absent':
        for j in range(3):
            e = go.donor(copies[(100000+3*seed+j) % 2], seed, world, j, head, shared)
            offers.append(e.weights[0][1])
    state = gs.State(values(head, initial), tuple(start.count(w) for w in WORDS),
                     tuple(offers), expected if demand is None else demand)
    if sum(state.demand) != 8:
        raise ValueError('expected eight applications')
    return state, Host(source, seed, tuple(head), initial, state)


def question(host, i, offset):
    s, word = host.state, WORDS[i]
    case = gg.scene(host.seed, word, s.counts[i]+offset, 6+2*i+offset, 'both')
    action = s.action(i)
    if offset:
        action = ACTIONS[1-ACTIONS.index(action)]
    _, visible = gg.apply(host.source, gg.roles(host.seed)[case.anchor], case, action, False)
    return word, action, visible


def observe(host, i, n, cache):
    observations = []
    for offset in range(n):
        key = i, offset
        if key not in cache:
            answer = question(host, i, offset)
            token = object()
            host._issued[token] = key, answer
            cache[key] = token
        token = cache[key]
        if type(token) is not object or token not in host._issued:
            raise ValueError('unconfirmed lesson')
        original, answer = host._issued[token]
        expected = ACTIONS[ACTIONS.index(host.state.action(i)) ^ offset]
        if original != key or answer[:2] != (WORDS[i], expected):
            raise ValueError('wrong paid question')
        observations.append(answer)
    return tuple(observations)


def transact(host, state, model, plan, cache):
    if (type(host) is not Host or state != host.state or type(plan) is not gs.Plan
            or plan not in gs.quotes(state, model)):
        raise ValueError('foreign or unquoted choice')
    n = 2 if plan.kind == 'teach' else int(plan.action is not None)
    lessons = observe(host, plan.index, n, cache)
    updated = values(list(host.head), host.initial+lessons)
    shown = lessons[0][2] if lessons else None
    final, imported = gs.execute(state, model, plan, shown, updated)
    return final, imported, lessons


def step(host, state, model, plan):
    return transact(host, state, model, plan, {})[:2]


def job(weights, demand):
    if not gs.vector(weights) or not gs.vector(demand) or min(demand) < 1 or sum(demand) != 8:
        raise ValueError('invalid application head')
    raw = go.go.project(weights, WORDS).pack()
    return raw.decode(), pin(raw), go.gk.order(demand)


def evaluate(host, plans):
    if type(plans) is not list or not plans:
        raise ValueError('expected decisions')
    go.validate(plans, len(plans))
    order = go.gk.order(host.state.demand)
    for plan in plans:
        by_word = dict(zip(order, plan, strict=True))
        if plan != [by_word[w] for w in order]:
            raise ValueError('inconsistent FT decision')
    # The same action in the same case is assessed only once.
    cache, results = {}, []
    cases = list(go.cases(host.seed, host.state.demand))
    for plan in plans:
        hits = []
        for j, ((_, case), a) in enumerate(zip(cases, plan, strict=True)):
            if (j, a) not in cache:
                role = gg.roles(host.seed)[case.anchor]
                cache[j, a] = gg.apply(host.source, role, case, ACTIONS[a], True)[0]
            hits.append(cache[j, a])
        if not results:
            before = hits
        changed = [j for j, a in enumerate(plan) if a != plans[0][j]]
        gained, lost = sum(hits[j] for j in changed), sum(before[j] for j in changed)
        ft.require(sum(hits)-gained+lost == sum(before), 'changed other use')
        results.append([sum(a << j for j, a in enumerate(plan)), sum(hits), len(changed), gained, lost])
    return results


def calibration(copies, head, seeds, gate=None):
    rows = {k: [] for k in gs.WIDTH if (k == 'gate') == (gate is None)}
    for seed in seeds:
        shared = {}
        for world in WORLDS:
            s, host = workshop(copies, seed, world, head, cache=shared)
            evidence = {}
            for i, w in enumerate(WORDS):
                pair = observe(host, i, 2, evidence)
                first, both = (gg.gg.score(head, host.initial+pair[:j], w) for j in (1, 2))
                offered = s.proposal(i)
                ask = Random(f'gs-target-{seed}-{w}')
                for j in range(2):
                    case = gg.scene(seed, w, j, i+4*j, 'both', True)
                    a = ask.randrange(2)
                    _, reward = gg.apply(host.source, gg.roles(seed)[case.anchor], case, ACTIONS[a], True)
                    def target(old, new):
                        return 2*(reward-1)*(int((new < 0) == a)-int((old < 0) == a))
                    if gate is None:
                        if offered and (offered < 0) != (first < 0):
                            rows['gate'].append((gs.controls(s, i, pair[0][2]), target(first, offered)))
                        continue
                    x = gs.features(s, i)
                    rows['one'].append((x, target(s.local[i], first)))
                    rows['teach'].append((x, target(s.local[i], both)))
                    if offered:
                        if x[8]:
                            rows['import'].append((x, target(s.local[i], offered)))
                        admit = gs.admit(s, gate, i, pair[0][2], first)
                        rows['check'].append((x, target(s.local[i], offered if admit else first)))
    return {k: gs.fit(v, gs.WIDTH[k]) for k, v in rows.items()}, {k: len(v) for k, v in rows.items()}


def train(copies, head, first, second):
    gate, n = calibration(copies, head, first)
    bids, m = calibration(copies, head, second, gate)
    return {**gate, **bids}, {**n, **m}


def controls(state):
    if not state.offers:
        return [state.local]*3
    own = go.go.expert('self', 'here', state.local)
    donors = tuple(go.go.expert(str(i), str(i), v) for i, v in enumerate(state.offers))
    peer = go.go.Receiver(WORDS, state.counts, go.Team.build('lab', donors, own))
    _, team, total, equal = peer.views()
    return [equal, team, tuple(v if state.counts[i] else total[i] for i, v in enumerate(state.local))]


def prepare(s, host, model):
    bids = gs.quotes(s, model)
    selected = gs.best(s, model)
    no_check = gs.best(s, model, exclude=('check',))
    focus = max(range(4), key=lambda j: Fraction(s.demand[j], gs.UNIT+abs(s.local[j])))
    def targeted(cost):
        if not cost:
            return bids[0]
        kind = 'one' if cost == 1 else 'teach'
        return next(b for b in bids if b.index == focus and b.kind == kind)
    cache = {}
    same, full, other, main = [transact(host, s, model, p, cache)
                               for p in (targeted(selected.cost), targeted(2), no_check, selected)]
    final, imported, lessons = main
    more = tuple(gg.paid(host.source, host.seed, 'both', w, s.counts[j]+2, 14+j)
                 for j, w in enumerate(WORDS))
    initial = values(list(host.head), host.initial+lessons)
    layer = gs.Layer(initial, imported, s.proposal(imported) if imported is not None else None)
    ft.require(layer.apply() == final, 'changed import')
    # Update the personal head under the overlay, including its occupied coordinate.
    personal = host.initial+lessons+more
    layer = layer.learn(values(list(host.head), personal))
    active = layer.apply()
    removed = (layer.withdraw(imported) if imported is not None else layer).apply()
    # Independent rebuild per activity, never using the layer or its history.
    direct = tuple(gg.gg.score(list(host.head), tuple(row for row in personal if row[0] == w), w)
                   for w in WORDS)
    ft.require(removed == direct, 'lost independent lesson')
    vectors = [s.local, same[0], full[0], other[0], *controls(s), final, tuple(active), removed]
    return [job(v, s.demand) for v in vectors], [selected.kind, selected.index, selected.cost,
                imported, [x[2] for x in lessons], no_check.kind, no_check.cost, len(cache)]


def summary(rows, seeds):
    def group(group):
        report = {}
        for i, arm in enumerate(ARMS):
            diffs = [sum(r[-1][7][1]-r[-1][i][1] for r in group if r[0] == seed) for seed in seeds]
            report[arm] = [sum(r[-1][i][1] for r in group), sum(diffs), sum(d > 0 for d in diffs),
                           sum(d < 0 for d in diffs), min(diffs), max(diffs)]
        return report
    result = {world: group([r for r in rows if r[1] == world]) for world in WORLDS}
    result['all'] = group(rows)
    ok = all(d > 0 and w > l for _, d, w, l, *_ in [result['all'][k] for k in ARMS[:4]])
    return result, ok and all(result[w]['local'][1] >= 0 for w in WORLDS)


def run(first=GATE, second=TRAIN, test=EXAM):
    first, second, test = [gg.validate(s, allowed) for s, allowed in
                           ((first, GATE), (second, TRAIN), (test, EXAM))]
    head, copies = gg2(), gg.hosts()
    before = [gg.fz.protected(h) for h in copies]
    model, counts = train(copies, head, first, second)
    ft.require(before == [gg.fz.protected(h) for h in copies], 'changed instruction host')
    copies, rows, jobs, expected = gg.hosts(), [], [], []
    for seed in test:
        shared = {}
        for world in WORLDS:
            s, host = workshop(copies, seed, world, head, cache=shared)
            batch, info = prepare(s, host, model)
            jobs.extend(batch)
            expected.extend(list(go.gm.Head.restore(raw.encode(), digest).solve([(w, (1,)) for w in order]))
                            for raw, digest, order in batch)
            rows.append([seed, world, s.demand, info])
    actions = go.validate(go.isolated(jobs), len(jobs))
    alone = go.validate(go.isolated(jobs[7::len(ARMS)]), len(rows))
    ft.require(actions == expected and alone == expected[7::len(ARMS)], 'changed restart')
    for j, row in enumerate(rows):
        seed, world, demand, _ = row
        source = ft.bind(copies[seed % 2], ['gs', seed])
        host = Host(source, seed, tuple(head), (), gs.State((0,)*4, (0,)*4, (), demand))
        row.append(evaluate(host, actions[j*len(ARMS):(j+1)*len(ARMS)]))
    ft.require(before == [gg.fz.protected(h) for h in copies], 'changed application host')
    results, passed = summary(rows, test)
    return dict(schema='vw-gs-1', gg2=go.gk.HEAD_ID, model=model, samples=counts, arms=ARMS,
                replay=pin(encode(actions)), isolated=pin(encode(alone)), rows=rows,
                fields=['choices', 'right', 'changed', 'gained', 'dropped'],
                summary=results, passed=passed)


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('usage: inquiry11gs.py')
    print(encode(run()).decode())
