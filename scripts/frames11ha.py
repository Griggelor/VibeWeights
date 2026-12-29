"""Pay each sender separately. Compare the imported rows on held-out tasks."""
from dataclasses import replace
from random import Random
from secrets import token_urlsafe
import sys

from vibeweights import frames11ha as frames
from vibeweights.alignment11gt import Frame
from vibeweights.fused11gm import Head, pin, wire
from vibeweights.fusion11gp2 import combine
from vibeweights.probe11gp import Move, Workshop
from vibeweights.roles11gw import Roles, advance
from vibeweights.specialists11gh import Team, dot

if __package__:
    from . import roles11gw as gw
else:
    import roles11gw as gw

gp, gh, lab, WORDS = gw.gp, gw.gh, gw.lab, gw.WORDS
# Freeze the two exact fits from docs/evidence/pt11/selection11gp/fusion11gp2.json.
FIT = (213320, 652574, -1169915, 1345094, -312675, -10907, 3435713, -1597275, 214568, 220751)
SHIFT = (-54112, 252543, 35557, 29787, 83950, -27771, -354517, -230739, -71933, -63202)
STARTS = range(96)
WORLDS = dict(ha=('aligned', 'independent'), he=('holes',), hi=('fault',),
             hm=('single', 'overlap'), hq=('switch',))
SPECIAL = dict(ha=('raw',), he=('reject',), hi=('omit', 'repeat'),
               hm=('rigid', 'free', 'all'), hq=('keep', 'all'))
ARMS = {k: ('local', 'target', *v, 'mean', 'gh', 'shift', 'selected') for k, v in SPECIAL.items()}
BUDGET = dict(ha=28, he=28, hi=28, hm=56, hq=56)


def evolve(seed, data, world, previous=()):
    slots, truth = data[:2]
    t = int(bool(previous))
    rank = Random(f'hm-focus-{seed}').sample(WORDS, 4)
    lines = []
    for j, line in enumerate(previous or tuple(gw.empty(s) for s in gw.SOURCES)):
        rules = {}
        for w in WORDS:
            distance = (rank.index(w)-j-t) % 4
            if distance == 0 or (world != 'single' and distance == 1):
                rules[w] = truth[w]
            else:
                rules[w] = gh.pattern(Random(f'hm-other-{seed}-{j}-{w}').randrange(512))
        lessons = gh.paid(f'hm-{seed}-{j}-{t}', WORDS, rules, slots, 96*t+24*j, 24)
        lines.append(advance(line, lessons, t))
    packets = {(e.source, w): Head.build({w: v}).pack() for e in lines for w, v in e.weights}
    return tuple(lines), packets


def survey(seed, world, packets, mode='adaptive', t=0):
    """Trusted host. A policy receives only the responses to actual questions."""
    if mode not in ('adaptive', 'raw', 'reject', 'omit', 'repeat'):
        raise ValueError('unknown survey mode')
    if not any(world in group for group in WORLDS.values()):
        raise ValueError('unknown survey condition')
    sources = sorted({s for s, w in packets})
    if not sources or set(packets) != {(s, w) for s in sources for w in WORDS}:
        raise ValueError('incomplete or inconsistent market')
    victim = Random(f'hi-victim-{seed}').choice(sources) if world == 'fault' else None
    holes = {'holes': 3, 'fault': 2}.get(world, 0)
    market, log = {}, []
    for source in sources:
        rng = Random(f'ha-frame-{seed}-{source}-{t}')
        frame = Frame(tuple(j*rng.choice((-1, 1)) for j in rng.sample(range(1, 10), 9)))
        missing = rng.sample(range(9), holes)
        live = [i for i in range(9) if i not in missing]
        fault = (rng.randrange(6), rng.choice(live)) if source == victim else None
        trace = []

        def send(q):
            return tuple(v if i in live else 0 for i, v in enumerate(frame.forward(q)))

        def sensor(q):
            values = tuple(-v if (len(trace), i) == fault else v for i, v in enumerate(send(q)))
            trace.append((q, values))
            return values

        if mode == 'raw':
            mapping = frames.Coordinates(tuple(range(1, 10)))
        else:
            mapping = frames.measure(9, sensor, 'omit' if mode == 'reject' else mode)
            expected = tuple(v if i in live and (mode != 'omit' or not fault or i != fault[1])
                             else 0 for i, v in enumerate(frame.axes))
            gh.require(mapping.axes == expected, 'false or lost correspondence')
        log.append([len(trace), mapping.axes])
        if not any(mapping.axes) or (mode == 'reject' and not all(mapping.axes)):
            continue
        for w in WORDS:
            raw = packets[source, w]
            rows = Head.restore(raw, pin(raw)).weights
            if len(rows) != 1 or rows[0][0] != w:
                raise ValueError('sender packet does not match the offered activity')
            values = rows[0][1]
            market[source, w] = (mapping, Head.build({w: send(values)}).pack())
    return market, log


def purchase(initial, market, omit=()):
    state, size = initial, 0
    for (s, w), (mapping, raw) in sorted(market.items()):
        if (s, w) not in omit:
            bought = mapping.receive(raw, pin(raw))
            state = gp.apply(state, Move('import', w, s), bought)
            size += len(raw)
    return state, size


def study(seed, data, stage, budget, calibration, previous=None, target=False, keep=False):
    """Allocate all unspent opportunities to real own lessons, with no exam access."""
    slots, truth, counts, demand, local, later = data[:6]
    market, log = calibration
    probes = sum(r[0] for r in log)
    if (type(budget) is not int or budget < probes+len(market)
            or any(type(n) is not int or n < 0 for n, _ in log)
            or stage not in (*WORLDS, 'first') or (keep and (previous is None or market))):
        raise ValueError('invalid calibration or unfunded purchase')
    if previous is not None:
        local, counts = previous.local, dict(previous.counts)
    initial = Workshop.start(token_urlsafe(24), local, counts, tuple(market), 'target' if target else 'uniform')
    before, size = purchase(initial, market)
    if keep:
        # The old purchases survive intact. Only new payments count this period.
        before = previous
    amount = budget-probes-len(market)
    lessons = []
    state = before
    for i in range(amount):
        if target:
            move = state.choose(demand, amount-i)
            w = move.word
        else:
            w = WORDS[i % len(WORDS)]
            move = Move('teach', w)
        j = dict(state.counts)[w]-counts[w]
        if stage == 'first':
            pool = slots[w][192:288]
        elif stage in ('hm', 'hq'):
            pool = slots[w][322:396]+slots[w][404:434]
        else:
            pool = slots[w][404:434]+sorted(set(range(512))-set(slots[w]))
        indices = pool[3*j:3*j+3] if target else pool[j:j+1]
        gh.require(len(indices) == (3 if target else 1), 'missing lesson pool')
        state, _, lesson, _ = gp.opportunity(state, move, tuple(map(gh.pattern, indices)), truth, {})
        lessons.append(lesson)
    paid = tuple(x-y for x, y in zip(state.costs, previous.costs if keep else (0,)*4, strict=True))
    gh.require(paid == (0, amount, len(market), 0) and sum(paid)+probes == budget, 'wrong price')
    lessons = tuple(lessons)
    return (state, gp.teach(state, later)), (lessons, lessons+later), [probes, paid[2], paid[1], size], initial


def select(state, paid, arm):
    if arm == 'mean':
        return state.head(), ()
    if arm == 'gh':
        return replace(state, mode='gh').head(), ()
    if arm == 'shift':
        return combine(state, SHIFT), ()
    if arm in ('free', 'rigid'):
        evidence = frames.evidence(state, paid)
        roles = Roles.begin(WORDS, gw.SOURCES)
        for k in range(0, len(paid)//len(WORDS), 2):
            feedback = tuple(tuple(evidence[s, w][k:k+2] for s in gw.SOURCES) for w in WORDS)
            roles = roles.update(feedback, memory='sum')
        chosen = tuple((gw.SOURCES[j], w) for w, j in zip(WORDS, roles.allocation(arm == 'free'), strict=True))
    elif arm in ('selected', 'keep'):
        chosen = frames.supported(state, paid)
    elif arm in ('all', 'raw', 'reject', 'omit', 'repeat'):
        chosen = tuple(r[:2] for r in state.deliveries)
    else:
        raise ValueError('unknown selection policy')
    return combine(frames.view(state, chosen), FIT), chosen


def rebuild(state, initial, market, paid):
    """Remove every HQ row and every source after lessons, one at a time."""
    raw = state.pack()
    saved = Workshop.restore(raw, pin(raw))
    taught = Team.build(initial.owner, (), initial.local).learn(paid).local
    gh.require(taught == saved.local, 'lost own lessons')
    heads = []
    for key in (*sorted(market), *((s,) for s in gw.SOURCES)):
        cut = frames.withdraw(saved, *key)
        omit = tuple(k for k in market if k[:len(key)] == key)
        fresh, _ = purchase(initial, market, omit)
        rebuilt = gp.teach(fresh, paid)
        actual = select(cut, paid, 'selected')
        gh.require(cut.local == rebuilt.local and cut.counts == rebuilt.counts and
                   cut.deliveries == rebuilt.deliveries and actual == select(rebuilt, paid, 'selected'),
                   'residual revoked delivery')
        heads.append(actual[0])
    return heads


def prelude(seed, data):
    lines, packets = evolve(seed, data, 'overlap')
    calibration = survey(seed, 'overlap', packets)
    first = (*data[:5], gh.paid(f'hq-first-{seed}', WORDS, data[1], data[0], 288, 4))
    prior, prepayments = {}, []
    for arm in ('local', 'target', 'selected'):
        states, lessons, costs, _ = study(seed, first, 'first', 56, calibration if arm == 'selected' else ({}, []),
                                          target=arm == 'target')
        prior[arm] = states[1]
        prepayments.append(costs)
    original, chosen = select(prior['selected'], lessons[1], 'selected')
    truth = dict(data[1])
    change = Random(f'hq-switch-{seed}').choice(WORDS)
    truth[change] = tuple(-x for x in truth[change])
    later = gh.paid(f'hq-later-{seed}', WORDS, truth, data[0], 434, 4)
    changed = (data[0], truth, *data[2:5], later, data[-1])
    new = evolve(seed, changed, 'switch', lines)[1]
    return changed, new, prior, [prepayments, calibration[1], encode(chosen), pin(original.pack())], WORDS.index(change)


def encode(keys):
    return sum(1 << (4*gw.SOURCES.index(s)+WORDS.index(w)) for s, w in keys)


def trial(seed, stage, world):
    if stage not in WORLDS or world not in WORLDS[stage]:
        raise ValueError('wrong stage or condition')
    data = gp.materials(seed)
    prior, history, change = {}, [], -1
    if stage == 'hq':
        data, packets, prior, history, change = prelude(seed, data)
    elif stage == 'hm':
        packets = evolve(seed, data, world)[1]
    else:
        packets = gp.market(seed, world if stage == 'ha' else 'aligned', data)[0]
    shared = survey(seed, world, packets, t=int(stage == 'hq'))
    runs = {'shared': study(seed, data, stage, BUDGET[stage], shared, prior.get('selected'))}
    for arm in ('local', 'target', *SPECIAL[stage]):
        if arm in ('all', 'rigid', 'free'):
            continue
        calibration = ({}, []) if arm in ('local', 'target', 'keep') else survey(seed, world, packets, arm)
        runs[arm] = study(seed, data, stage, BUDGET[stage], calibration,
                          prior.get('selected' if arm == 'keep' else arm), arm == 'target', arm == 'keep')
    heads, costs, roles = [], [], []
    for arm in ARMS[stage]:
        states, lessons, price, _ = runs.get(arm, runs['shared'])
        costs.append(price)
        for state, paid in zip(states, lessons, strict=True):
            if arm in ('local', 'target'):
                head = state.head()
            else:
                method = 'all' if arm == 'selected' and stage not in ('hm', 'hq') else arm
                head, keys = select(state, paid, method)
                if arm in ('selected', 'free', 'rigid', 'keep'):
                    roles.append(encode(keys))
            heads.append(head)
    cuts = []
    if stage == 'hq':
        states, lessons, _, initial = runs['shared']
        cuts = rebuild(states[1], initial, shared[0], lessons[1])
    row = [seed, stage, world, tuple(data[2].values()).index(0), change, shared[1], costs, roles, history]
    return row, data[1], data[-1], heads, cuts


def summary(rows):
    results = {}
    for stage, names in WORLDS.items():
        for world in names:
            group = [r for r in rows if r[1:3] == [stage, world]]
            arms = ARMS[stage]
            out = dict(costs=[list(map(sum, zip(*values, strict=True)))
                              for values in zip(*(r[6] for r in group), strict=True)])
            for period, label in enumerate(('purchase', 'later')):
                scores = [r[9][period::2] for r in group]
                singles = [[int(v[:6], 16) for v in m] for m in scores]
                triples = [[int(v[6:], 16) for v in m] for m in scores]
                diffs = {arm: gh.diff([m[-1].bit_count()-m[i].bit_count() for m in triples])
                         for i, arm in enumerate(arms[:-1])}
                parts = dict(singles=[sum(map(int.bit_count, m)) for m in zip(*singles, strict=True)],
                             triples=[sum(map(int.bit_count, m)) for m in zip(*triples, strict=True)],
                             gap=[sum((m[i] & (63 << (6*r[3]))).bit_count()
                                      for r, m in zip(group, singles, strict=True)) for i in range(len(arms))],
                             diff=diffs, passed=all(d > 0 and w > l for d, w, l, *_ in diffs.values()))
                if stage == 'hi':
                    parts['passed'] &= all(r[6][-1][0] < r[6][3][0] for r in group)
                for key, masks in [('singles', singles), ('triples', triples)]:
                    parts[key+'_gain_loss'] = [[sum((m[i] & ~m[j]).bit_count() for m in masks)
                                                for i, j in ((-1, a), (a, -1))] for a in range(len(arms)-1)]
                if stage in ('hm', 'hq'):
                    masks = [r[7][-2+period] for r in group]
                    counts = [(m & (0x1111 << i)).bit_count() for m in masks for i in range(4)]
                    parts['roles'] = [counts.count(0), counts.count(1), sum(n > 1 for n in counts),
                                      sum((m & (15 << (4*j))).bit_count() > 1 for m in masks for j in range(4))]
                if stage == 'hq':
                    stable = [[b & ~(63 << (6*r[4])) for b in m] for r, m in zip(group, singles, strict=True)]
                    parts['stable'] = [sum(map(int.bit_count, m)) for m in zip(*stable, strict=True)]
                    parts['stable_gain_loss'] = [[sum((m[i] & ~m[j]).bit_count() for m in stable)
                                                  for i, j in ((-1, a), (a, -1))] for a in range(len(arms)-1)]
                out[label] = parts
            results[world] = out
    return results


def run(starts=STARTS):
    gh.validate(starts, STARTS)
    rows, jobs, plans, solos, removed, expected, goals = [], [], [], [], [], [], []
    for j, (stage, names) in enumerate(WORLDS.items()):
        for offset in starts:
            seed = 28000+100*j+offset
            for world in names:
                row, truth, tasks, heads, cuts = trial(seed, stage, world)
                rows.append(row)
                jobs.append(lab.job(heads, tasks))
                solos.append(lab.job(heads[-2:], tasks))
                plans.append([h.solve(tasks) for h in heads])
                goals.append([int(dot(truth[w], x) < 0) for w, x in tasks])
                if cuts:
                    removed.append(lab.job(cuts, tasks))
                    expected.append([h.solve(tasks) for h in cuts])
    answers, replay = lab.restart(jobs)
    alone, isolated = lab.restart(solos)
    after, revoked = lab.restart(removed)
    gh.require(wire(plans) == wire(answers) and wire(alone) == wire([a[-2:] for a in plans])
               and wire(after) == wire(expected), 'changed result after isolated restart')
    for row, correct, actions in zip(rows, goals, answers, strict=True):
        row.append(gp.scores(correct, actions))
    results = summary(rows)
    return dict(schema='vw-ha-1', arms=ARMS, budget=BUDGET, fit=FIT, shift=SHIFT,
                fields=['seed', 'stage', 'world', 'gap', 'change', 'surveys', 'costs', 'roles', 'prior', 'masks'],
                rows=rows, summary=results, replay=replay, isolated=isolated, removed=revoked,
                cuts=sum(map(len, after)), passed=all(v['later']['passed'] for v in results.values()))


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('usage: frames11ha.py')
    print(wire(run()).decode())
