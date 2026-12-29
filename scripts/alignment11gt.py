"""Pay for six coordinate probes, then make real GP purchases or learn locally."""
from dataclasses import replace
from random import Random
from secrets import token_urlsafe
import sys

from vibeweights import fused11gm as gm
from vibeweights.alignment11gt import Frame, hybrid, infer, questions
from vibeweights.probe11gp import Workshop
from vibeweights.specialists11gh import Team, dot, pin, wire

if __package__:
    from . import probe11gp as gp
else:
    import probe11gp as gp

lab, gh, WORDS = gp.lab, gp.gh, gp.WORDS
STARTS = range(22512, 22640)
WORLDS = ('same', 'permuted', 'conflict', 'fault')
ARMS = ('round', 'target', 'raw_mean', 'raw_gh', 'random', 'mean', 'gh', 'probe', 'selected')
BUDGET = 14
MODES = ('round', 'target', 'uniform', 'gh', 'uniform', 'uniform', 'gh', 'selected', 'uniform')


def setup(seed, world):
    if world not in WORLDS:
        raise ValueError('unknown frame condition')
    rng = Random(f'gt-axes-{seed}')
    axes = tuple(j*rng.choice((-1, 1)) for j in rng.sample(range(1, 10), 9))
    return Frame(tuple(range(1, 10)) if world == 'same' else axes)


def calibrate(seed, frame, random, fault):
    rng = Random(f'gt-random-{seed}')
    anchors = (tuple(tuple(rng.choice((-2, 2)) for _ in range(9)) for _ in range(6))
               if random else questions(9))
    flip = Random(f'gt-error-{seed}').randrange(54) if fault else None
    samples = []
    for i, x in enumerate(anchors):
        y = tuple(-v if i*9+j == flip else v for j, v in enumerate(frame.forward(x)))
        samples.append((x, y))
    mapping = infer(tuple(samples))
    gh.require(mapping is None or mapping == frame, 'accepted false alignment')
    return mapping, len(samples)


def transmit(packets, frame):
    rows = {}
    for key, raw in packets.items():
        w, v = gm.Head.restore(raw, pin(raw)).weights[0]
        rows[key] = gm.Head.build({w: frame.forward(v)}).pack()
    return rows


class Market:
    """Host only. No weights disclosed until the GP event."""
    def __init__(self, packets, mapping):
        self.packets = packets
        self.mapping = mapping

    def __getitem__(self, key):
        raw = self.packets[key]
        return raw if self.mapping is None else self.mapping.receive(raw, pin(raw))


def removal(after, initial, later):
    saved = Workshop.restore(after.pack(), pin(after.pack()))
    own = Team.build(initial.owner, (), initial.local).learn(later).local
    gh.require(saved.local == own, 'changed local feedback')
    heads = []
    for entry in saved.deliveries:
        cut = saved.withdraw(*entry[:2])
        remaining = tuple(r for r in saved.deliveries if r != entry)
        fresh = replace(initial, local=own, counts=saved.counts, deliveries=remaining,
                        costs=(0, 0, len(remaining), 0), history=pin(wire(remaining)))
        head = hybrid(cut)
        gh.require(cut.deliveries == fresh.deliveries and head.pack() == hybrid(fresh).pack(),
                   'damaged surviving row')
        heads.append(head)
    return heads


def branch(data, extra, packets, arm, calibration):
    slots, truth, counts, demand, local, later, _ = data
    mapping, price = calibration
    mode = MODES[ARMS.index(arm)]
    if price and mapping is None:
        mode = 'target'
    market = Market(packets, mapping)
    state = initial = Workshop.start(token_urlsafe(24), local, counts, tuple(packets), mode)
    compile_ = hybrid if arm in ('random', 'selected') and mapping else Workshop.head
    size, path = 0, []
    for t in range(BUDGET-price):
        move = state.choose(demand, BUDGET-price-t)
        w = move.word
        pool = ()
        if move.kind in ('teach', 'check'):
            indices = slots[w][404+3*t:407+3*t] if t < 10 else extra[w][3*(t-10):3*(t-9)]
            pool = tuple(gh.pattern(i) for i in indices)
            gh.require(len(pool) == 3, 'missing local question')
        state, _, _, _ = gp.opportunity(state, move, pool, truth, market)
        if move.kind == 'import':
            size += len(packets[move.source, w])
        path.append(gp.CODES.index(move))
    gh.require(sum(state.costs)+price == BUDGET, 'unaccounted payment')
    after = gp.teach(state, later)
    cuts = []
    if arm == 'selected' and mapping:
        gh.require(len(state.deliveries) == 8, 'incomplete calibrated transfer')
        cuts = removal(after, initial, later)
    return (compile_(state), compile_(after)), bytes(path).hex(), size, cuts


def prepare(seed, world, data, original, extra):
    host = setup(seed, world)
    market = transmit(original, host)
    fault = world == 'fault'
    designed = calibrate(seed, host, False, fault)
    random = calibrate(seed, host, True, fault)
    gh.require((designed[0] is None) == fault and designed[1] == random[1] == 6, 'sensor failure')
    results = [branch(data, extra, market, arm, (None, 0) if i < 4 else random if i == 4 else designed)
               for i, arm in enumerate(ARMS)]
    baseline = Workshop.start(token_urlsafe(24), data[4], data[2], (), 'target').head()
    models = [h for both, *_ in results for h in both]+[baseline]
    row = [seed, world, list(data[2].values()), [c[0] is not None for c in (random, designed)],
           [r[1] for r in results], [r[2] for r in results]]
    return models, results[-1][3], row


def summary(rows):
    results = {}
    for world in WORLDS:
        group = [r for r in rows if r[1] == world]
        out = dict(recovered=[sum(part) for part in zip(*(r[3] for r in group), strict=True)])
        for k, stage in enumerate(('purchase', 'later')):
            positions = [range(k, 2*len(ARMS), 2) for _ in group]
            values = [[r[6][j] for j in indices] for r, indices in zip(group, positions, strict=True)]
            totals = [[int(v[6:], 16).bit_count() for v in m] for m in values]
            singles = [[int(v[:6], 16).bit_count() for v in m] for m in values]
            gaps = [[((int(v[:6], 16) >> (6*r[2].index(0))) & 63).bit_count() for v in m]
                    for r, m in zip(group, values, strict=True)]
            diffs = {a: gh.diff([v[-1]-v[i] for v in totals]) for i, a in enumerate(ARMS[:-1])}
            out[stage] = dict(triples=list(map(sum, zip(*totals, strict=True))),
                              singles=list(map(sum, zip(*singles, strict=True))),
                              gap=list(map(sum, zip(*gaps, strict=True))), diffs=diffs,
                              passed=all(diffs[a][0] > 0 and diffs[a][1] > diffs[a][2] for a in ARMS[:5]))
        results[world] = out
    return results


def run(starts=STARTS):
    gh.validate(starts, STARTS)
    rows, jobs, plans, cuts, expected, groups = [], [], [], [], [], []
    for seed in starts:
        data = gp.materials(seed)
        tasks = data[-1]
        extra = {w: sorted(set(range(512))-set(s))[:12] for w, s in data[0].items()}
        market = {name: gp.market(seed, name, data)[0] for name in ('aligned', 'independent')}
        for world in WORLDS:
            original = market['independent' if world == 'conflict' else 'aligned']
            heads, removed, row = prepare(seed, world, data, original, extra)
            rows.append(row)
            jobs.append(lab.job(heads, tasks))
            plans.append([h.solve(tasks) for h in heads])
            cuts.append(lab.job(removed, tasks))
            expected.append([h.solve(tasks) for h in removed])
            groups.append(lab.job(heads[-3:-1], tasks))
    answers, digest = lab.restart(jobs)
    alone, separated = lab.restart(groups)
    after, removed = lab.restart(cuts)
    gh.require(wire(answers) == wire(plans) and wire(alone) == wire([v[-3:-1] for v in plans])
               and wire(after) == wire(expected), 'changed result after restart')
    for row, (_, tasks), choices in zip(rows, jobs, answers, strict=True):
        truth = {w: gh.target(row[0], w) for w in WORDS}
        goals = [int(dot(truth[w], x) < 0) for w, x in tasks]
        row.append(gp.scores(goals, choices))
    results = summary(rows)
    return dict(schema='vw-gt-1', arms=ARMS, budget=BUDGET, costs=dict(each_donor=792, prior=14, later=16),
                probes=[0]*4+[6]*5, fields=['seed', 'world', 'counts', 'accepted', 'moves', 'bytes', 'masks'],
                rows=rows, summary=results, replay=digest, isolated=separated, removed=removed,
                passed=all(results[w]['purchase']['passed'] for w in ('permuted', 'conflict')))


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('usage: alignment11gt.py')
    print(wire(run()).decode())
