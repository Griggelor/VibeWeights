"""PT11IV, paired order-level credit under the original HZ limits."""
from random import Random
import sys

from vibeweights import budget11hz as b, joint11iv as iv
from vibeweights.fused11gm import pin, wire
from vibeweights.lineage11hu import Ledger, Pupil
from vibeweights.specialists11gh import Expert, Team, dot

if __package__:
    from . import budget11hz as hz
else:
    import budget11hz as hz

WORDS, UNIT, require = hz.WORDS, hz.UNIT, hz.gh.require
LEARNING = range(29552, 29808)
TEST = range(29808, 30576)
ARMS = (*b.ACTIONS, 'order', 'ic_flip', 'ic', 'historical', 'local_peers', 'pooled',
        'reverse', 'unfiltered', 'iv')
CHANGE = ('frozen', 'keep', 'ik')
FOLLOW = ('original', 'negative', 'mix')
FIELDS = ('seed', 'stage', 'slots', 'change', 'rare', 'host_bytes', 'previous', 'plans',
          'bytes', 'head_bytes', 'cuts', 'changed', 'routes', 'different', 'masks')


def learn(starts):
    historical, _ = hz.learn(hz.LEARNING)
    single, joint, local, pooled = {}, {}, {}, {}
    log = []
    for seed in starts:
        ledger, _, counts, observe, costs, *_ = next(hz.scenes(seed))
        plan = tuple(Random(f'hz-pilot-{seed}').sample(hz.PILOTS[seed % 4].split(), 4))
        delivery = hz.send(ledger, plan, 6)
        result = iv.measure(WORDS, ledger.receiver.local, observe(), delivery.head)
        log.append([seed, hz.code(plan), result.single, result.joint, result.local_peers,
                    result.solved, costs, len(delivery.packets)*UNIT])
        iv.accumulate(single, counts, plan, result.single, single=True)
        iv.accumulate(joint, counts, plan, result.joint)
        iv.accumulate(local, counts, plan, result.local_peers)
        iv.accumulate(pooled, counts, plan, result.joint, pooled=True)
    return (historical, single, joint, local, pooled), log


def first(scene, tables):
    ledger, needs, counts, observe, costs = scene[:5]
    plans = (iv.choose(needs, counts, 6*UNIT, tables[2]),
             b.choose(needs, counts, 6*UNIT, tables[1]))
    # Separate paid arms, matched feedback. Neither sees the other purchase.
    bought = [hz.send(ledger, p, 6) for p in plans]
    labels = observe()
    gains = iv.measure(WORDS, ledger.receiver.local, labels, bought[0].head).joint
    other = b.credit(WORDS, ledger.receiver.local, labels, bought[1].head)
    record = [costs, list(map(hz.code, plans)), [len(x.packets)*UNIT for x in bought], gains, other]
    return record, ((plans[0], gains), (plans[1], other)), labels


def purchases(needs, counts, n, tables, past, follow=False):
    historical, single, joint, local, pooled = tables
    limit = n*UNIT
    plans = hz.purchases(needs, counts, n, single, None)[:-1]
    plans.extend([b.choose(needs, counts, limit, historical),
                  iv.choose(needs, counts, limit, local),
                  iv.choose(needs, counts, limit, pooled, pooled=True)])
    chosen = iv.choose(needs, counts, limit, joint, previous=past[0] if past else None)
    if follow:
        adjusted = tuple(c-8 for c in counts)
        require(iv.choose(needs, adjusted, limit, joint) == past[0][0], 'lost first decision')
        original = chosen
        chosen = iv.choose(needs, adjusted, limit, joint, previous=past[0])
    plans.append(tuple(a[::-1] if a in ('XY', 'YX') else a for a in chosen))
    plans.append(tuple('double' if a in ('XY', 'YX') else a for a in chosen))
    plans.append(chosen)
    if past:
        plans.extend([iv.choose(needs, counts, limit, joint), past[0][0],
                      b.choose(needs, counts, limit, single, previous=past[1])])
    if follow:
        losses = past[0][0], tuple(min(x, 0) for x in past[0][1])
        plans.extend([original, iv.choose(needs, adjusted, limit, joint, previous=losses),
                      iv.choose(needs, adjusted, limit, joint, previous=past[0], retain_mix=True)])
    plans.append(('flat',)*4)
    return plans


def revoke(seed, initial, feedback, scene, plan, before):
    """Rebuild from both periods' own lessons, with the cumulative cut omitted."""
    ledger, *_, market, base, counts = scene
    order = ''.join(Random(f'iv-cut-{seed}').sample(b.SOURCES, 6))
    current = ledger
    history = initial.receiver.batch + feedback + ledger.receiver.batch
    own = Team.build('site', (), base).learn(history).local
    totals = tuple(sorted((w, n+sum(v == w for v, _, _ in history)) for w, n in counts.items()))
    receiver = Pupil(own, totals, ledger.receiver.batch)
    relays = []
    for a, z in zip(initial.relays, ledger.relays, strict=True):
        name = a.local.source
        all_rows = a.batch+z.batch
        learned = Expert.train(name, name, all_rows)
        paid = tuple(sorted((w, sum(v == w for v, _, _ in all_rows)) for w in WORDS))
        relays.append(Pupil(learned, paid, z.batch))
    for j, source in enumerate(order):
        current = current.withdraw(source)
        cut = order[:j+1]
        clean = Ledger(receiver, hz.align(market, cut),
                       tuple(p for p in relays if p.local.source not in cut))
        actual = hz.send(current, plan, 6)
        mask = sum(1 << b.SOURCES.index(v) for v in cut)
        require(current == clean and actual == hz.send(clean, plan, 6)
                and not any(p[2] & mask for p in actual.packets), 'residual source or lost lesson')
        yield source, actual, int(before.head != actual.head)
        before = actual
    require(before.head.weights == own.weights and not before.packets, 'lost own history')


def trial(seed, stage, n, tables):
    path = hz.scenes(seed)
    scene = next(path)
    past, previous = None, []
    follow = stage in ('relative', 'confirm')
    if stage == 'switch' or follow:
        initial = scene[0]
        previous, past, feedback = first(scene, tables)
        scene = next(path)
    ledger, needs, counts, _, costs, change, tasks, truth = scene[:8]
    plans = purchases(needs, counts, n, tables, past, follow)
    outputs = [hz.send(ledger, p, n) for p in plans[:-1]] + [hz.send(ledger, plans[-1], 24)]
    main = ARMS.index('iv')
    require(outputs[-1].head == ledger.compose(hz.ha.FIT, 'flat').head, 'bad reference')
    require(len({len(x.packets) for x in outputs[main-2:main+1]}) == 1, 'unequal cost')
    cuts = list(revoke(seed, initial, feedback, scene, plans[main], outputs[main])) if stage == 'switch' else []
    deliveries = outputs + [d for _, d, _ in cuts]
    heads = [d.head for d in deliveries]
    row = [seed, stage, n, change, needs.index(min(needs)), costs, previous,
           list(map(hz.code, plans)), [len(d.packets)*UNIT for d in deliveries],
           [len(h.pack()) for h in heads], ''.join(s for s, _, _ in cuts), [e for _, _, e in cuts],
           pin(wire([d.routes for d in deliveries])), sum(1 << k for k, h in enumerate(heads)
                                                          if h != heads[main])]
    return row, heads, tasks, [int(dot(truth[w], x) < 0) for w, x in tasks]


def report(rows):
    stage, n = rows[0][1:3]
    follow = stage in ('relative', 'confirm')
    arms = ARMS + (CHANGE if stage == 'switch' or follow else ()) + (FOLLOW if follow else ()) + ('full',)
    main = arms.index('iv')
    triples = [[int(v[6:], 16) for v in r[-1]] for r in rows]
    single = [[int(v[:6], 16) for v in r[-1]] for r in rows]
    def sums(values):
        return list(map(sum, zip(*values, strict=True)))
    def count(values):
        return sums([[x.bit_count() for x in a] for a in values])
    rare = [[x & (63 << (6*r[4])) for x in a] for r, a in zip(rows, single, strict=True)]
    stable = [[x & ~(63 << (6*r[3])) for x in a] for r, a in zip(rows, single, strict=True)]
    diff = {}
    for i, label in enumerate(arms):
        if main == i:
            continue
        d = [x[main].bit_count()-x[i].bit_count() for x in triples]
        diff[label] = [sum(d), sum(y > 0 for y in d), sum(y < 0 for y in d),
                       sum((x[main] & ~x[i]).bit_count() for x in triples),
                       sum((x[i] & ~x[main]).bit_count() for x in triples),
                       sum(r[7][i] != r[7][main] for r in rows), sum((r[13] >> i) & 1 for r in rows)]
    success = all(d[0] > 0 and d[1] > d[2] for label, d in diff.items() if label != 'full')
    return dict(arms=arms, limit=n*UNIT, starts=len(rows), singles=count(single), rare=count(rare),
                stable=count(stable) if stage == 'switch' or follow else [], triples=count(triples),
                bytes=sums([r[8] for r in rows]), diff=diff, advantage=success,
                changed=sums([r[11] for r in rows]), max_head=max(max(r[9]) for r in rows))


def run(pilots=LEARNING, starts=TEST):
    hz.gh.validate(pilots, LEARNING)
    hz.gh.validate(starts, TEST)
    tables, history = learn(pilots)
    rows, jobs, goals, expected = [], [], [], []
    for seed in starts:
        stage = ('main', 'limits', 'switch', 'repeat', 'relative', 'confirm')[(seed-TEST.start)//128]
        for n in ((3, 8) if stage == 'limits' else (6,)):
            row, heads, tasks, targets = trial(seed, stage, n, tables)
            rows.append(row)
            jobs.append(hz.lab.job(heads, tasks))
            expected.append([h.solve(tasks) for h in heads])
            goals.append(targets)
    answers, replay = hz.lab.restart(jobs)
    require(wire(answers) == wire(expected), 'isolated mismatch')
    for row, goal, actual in zip(rows, goals, answers, strict=True):
        row.append(hz.gp.scores(goal, actual))
    groups = sorted({(r[1], r[2]) for r in rows})
    fees = dict(prior=14, upstream_per_period=384, probes_per_period=24,
                relay_per_period=48, receiver_per_period=24, feedback_pilot_or_first_switch=8)
    return dict(schema='vw-iv-1', lessons=fees, unit=UNIT, words=WORDS, actions=b.ACTIONS,
                fit=hz.ha.FIT, pilot=history, fields=FIELDS, rows=rows, replay=replay,
                summary={f'{s}{n}': report([r for r in rows if r[1:3] == [s, n]]) for s, n in groups})


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('usage: joint11iv.py')
    print(wire(run()).decode())
