"""HZ, IC, IG and IK. Only a paid pilot and the first IK purchase teach the planner."""
from random import Random
import sys

from vibeweights import budget11hz as b
from vibeweights.fused11gm import Head, pin, wire
from vibeweights.lineage11hu import Ledger, Pupil
from vibeweights.specialists11gh import Expert, Team, dot

if __package__:
    from . import lineage11hu as hu
else:
    import lineage11hu as hu

ha, gp, gh, lab, WORDS = hu.ha, hu.gp, hu.gh, hu.lab, hu.WORDS
LEARNING = range(29296, 29360)
STARTS = range(29360, 29552)
ARMS = (*b.ACTIONS, 'order', 'flip', 'learn', 'keep', 'update', 'full')
PILOTS = ('XY YX X Y', 'direct YX - -', 'flat - - -', 'direct XY - -')
UNIT = b.PACKET.size


def align(market, excluded=''):
    grouped = {}
    for (s, word), (axes, packet) in market.items():
        if s not in excluded:
            raw = axes.receive(packet, pin(packet))
            ((key, row),) = Head.restore(raw, pin(raw)).weights
            gh.require(key == word, 'misdirected row')
            grouped.setdefault(s, {})[word] = row
    return tuple(Expert.build(s, s, rows) for s, rows in sorted(grouped.items()))


def teach(seed, slots, truth, t, previous, prior):
    # The stage budget covers both intermediaries, receiver and outcome labels.
    account = b.Allowance(80)

    def pay(source, start, n):
        account.charge(n*len(WORDS))
        return gh.paid(f'hz-{seed}-{t}-{source}', WORDS, truth, slots, start, n)

    pupils = {}
    for j, name in enumerate('XY'):
        batch = pay(name, 292+12*t+6*j, 6)
        local, counts = (prior[name].local, prior[name].counts) if t else (
            ha.gw.empty(name), tuple(sorted((w, 0) for w in WORDS)))
        pupils[name] = Pupil.teach(local, counts, batch)
    start = 322 if t else 192
    own = Pupil.teach(*previous, pay('R', start, 6))
    paid = []

    def observe():
        feedback = pay('feedback', start+6, 2)
        gh.require(account.spent == 80, 'incorrect stage bill')
        paid.append(feedback)
        return feedback

    return own, pupils, observe, paid


def material(seed):
    # Same GP pools. Do not request its unrelated later labels or its second exam.
    slots = {w: Random(f'gp-input-{seed}-{w}').sample(range(512), 468) for w in WORDS}
    original = {w: gh.target(seed, w) for w in WORDS}
    counts = dict(zip(WORDS, Random(f'gp-counts-{seed}').sample((0, 2, 4, 8), 4)))
    demand = dict(zip(WORDS, Random(f'gp-demand-{seed}').sample((12, 16, 20, 24), 4)))
    records = tuple(row for w, n in counts.items() for row in
                    gh.paid(f'gp-own-{seed}-{w}', (w,), original, slots, 396, n))
    base = Expert.build('local', 'own', dict.fromkeys(WORDS, (0,)*9))
    return slots, original, counts, demand, Team.build('site', (), base).learn(records).local


def exams(slots, demand, t):
    start = 438 if t else 338
    single = [(w, gh.pattern(index)) for w in WORDS for index in slots[w][start:start+6]]
    pool = {w: iter(slots[w][start+6:start+30]) for w in WORDS}
    triples = [(w, gh.pattern(next(pool[w]))) for leave in WORDS
               for _ in range(24-demand[leave]) for w in WORDS if w != leave]
    return tuple(single+triples)


def scenes(seed):
    slots, original, counts, demand, base = material(seed)
    change = Random(f'hq-switch-{seed}').choice(WORDS)
    lines, pupils = (), {}
    previous = base, tuple(sorted(counts.items()))
    for t, world in enumerate(('overlap', 'switch')):
        truth = dict(original)
        if t:
            truth[change] = tuple(-x for x in truth[change])
        lines, packets = ha.evolve(seed, (slots, truth), world, lines)
        market, log = ha.survey(seed, world, packets, t=t)
        roots = align(market)
        gh.require(roots == lines and [r[0] for r in log] == [6]*4, 'alignment failure')
        own, pupils, observe, paid = teach(seed, slots, truth, t, previous, pupils)
        ledger = Ledger(own, roots, tuple(pupils.values()))
        events = exams(slots, demand, t)
        costs = [sum(len(p) for _, p in market.values()), len(ledger.pack())]
        totals = tuple(dict(own.counts)[w] for w in WORDS)
        external = yield (ledger, tuple(demand.values()), totals, observe, costs,
                          WORDS.index(change), events, truth, market, base, counts)
        # Reuse feedback only after a real choice, never during the purchase.
        if t == 0:
            if external is not None or len(paid) != 1:
                raise ValueError('missing or substituted feedback')
            updated = Pupil.teach(own.local, own.counts, paid[0])
            previous = updated.local, updated.counts


def code(plan):
    return ''.join(str(b.ACTIONS.index(a)) for a in plan)


def send(ledger, plan, n):
    return b.forward(ledger, WORDS, plan, ha.FIT, n*UNIT)


def learn(starts):
    stats, history = {}, []
    for seed in starts:
        ledger, _, counts, observe, costs, *_ = next(scenes(seed))
        plan = tuple(Random(f'hz-pilot-{seed}').sample(PILOTS[seed % 4].split(), 4))
        delivery = send(ledger, plan, 6)
        gains = b.credit(WORDS, ledger.receiver.local, observe(), delivery.head)
        history.append([seed, code(plan), gains, costs, len(delivery.packets)*UNIT])
        for a, n, gain in zip(plan, counts, gains, strict=True):
            if a != '-':
                bucket = stats.setdefault((n > 8, a), [0, 0])
                bucket[0] += gain
                bucket[1] += 1
    return stats, history


def purchases(needs, counts, n, stats, past):
    limit = n*UNIT
    chosen = b.choose(needs, counts, limit, stats)
    plans = [b.fixed(needs, limit, a) for a in b.ACTIONS]
    plans.append(b.choose(needs, counts, limit, stats, allowed=('-', 'XY', 'YX')))
    plans.append(tuple(a[::-1] if a in ('XY', 'YX') else a for a in chosen))
    plans.append(chosen)
    if past:
        plans.append(b.fixed(needs, limit, '-', past[0]))
        plans.append(b.choose(needs, counts, limit, stats, previous=past))
    plans.append(('flat',)*4)
    return plans


def revoke(seed, scene, plan, before):
    ledger, *_, market, base, counts = scene
    order = ''.join(Random(f'hz-revoke-{seed}').sample(b.SOURCES, 6))
    current = ledger
    for j, s in enumerate(order):
        current = current.withdraw(s)
        cut = order[:j+1]
        # Independently relearn the intermediate rows and replay the sensor deliveries.
        relays = tuple(Pupil(Expert.train(p.local.source, p.local.origin, p.batch), p.counts, p.batch)
                       for p in ledger.relays if p.local.source not in cut)
        batch = ledger.receiver.batch
        own = Team.build('site', (), base).learn(batch).local
        paid = tuple(sorted((w, k+sum(v == w for v, _, _ in batch)) for w, k in counts.items()))
        fresh = Ledger(Pupil(own, paid, batch), align(market, cut), relays)
        rebuilt = send(fresh, plan, 6)
        after = send(current, plan, 6)
        removed = sum(1 << b.SOURCES.index(name) for name in cut)
        gh.require(fresh == current and rebuilt == after and not any(
            packet[2] & removed for packet in after.packets), 'residual source')
        yield s, after, int(after.head != before.head)
        before = after
    gh.require(before.head.weights == ledger.receiver.local.weights, 'own lessons lost')


def trial(seed, stage, n, stats):
    path = scenes(seed)
    scene = next(path)
    past, previous = None, []
    if stage == 'ik':
        ledger, needs, counts, observe, costs = scene[:5]
        plan = b.choose(needs, counts, 6*UNIT, stats)
        delivery = send(ledger, plan, 6)
        feedback = observe()
        gains = b.credit(WORDS, ledger.receiver.local, feedback, delivery.head)
        previous = [code(plan), gains, costs, len(delivery.packets)*UNIT]
        past = plan, gains
        scene = next(path)
    ledger, needs, counts, observe, costs, change, tasks, truth = scene[:8]
    plans = purchases(needs, counts, n, stats, past)
    outputs = [send(ledger, p, 24 if j == len(plans)-1 else n) for j, p in enumerate(plans)]
    gh.require(outputs[-1].head == ledger.compose(ha.FIT, 'flat').head, 'bad HU reference')
    cuts = list(revoke(seed, scene, plans[12], outputs[12])) if stage == 'ig' else []
    # Exam labels are never used as feedback. No extra lessons on a scoring-only stage.
    deliveries = outputs + [d for _, d, _ in cuts]
    row = [seed, stage, n, change, costs, previous, list(map(code, plans)),
           [len(d.packets)*UNIT for d in deliveries], [len(d.head.pack()) for d in deliveries],
           ''.join(s for s, _, _ in cuts), [e for _, _, e in cuts],
           pin(wire([d.routes for d in deliveries]))]
    heads = [d.head for d in deliveries]
    return row, heads, tasks, [int(dot(truth[w], x) < 0) for w, x in tasks]


def report(rows):
    stage, n = rows[0][1:3]
    labels = ARMS if stage == 'ik' else (*ARMS[:13], 'full')
    main = labels.index({'hz': 'XY', 'ic': 'learn', 'ig': 'learn', 'ik': 'update'}[stage])
    masks = [[int(x[6:], 16) for x in r[-1]] for r in rows]
    single = [[int(x[:6], 16) for x in r[-1]] for r in rows]
    def sums(values):
        return list(map(sum, zip(*values, strict=True)))
    def count(values):
        return sums([[x.bit_count() for x in a] for a in values])
    stable = [[x & ~(63 << (6*r[3])) for x in a] for r, a in zip(rows, single, strict=True)]
    diff = {}
    for i, label in enumerate(labels):
        if main == i:
            continue
        d = [x[main].bit_count()-x[i].bit_count() for x in masks]
        diff[label] = [sum(d), sum(y > 0 for y in d), sum(y < 0 for y in d),
                       sum((x[main] & ~x[i]).bit_count() for x in masks),
                       sum((x[i] & ~x[main]).bit_count() for x in masks), min(d), max(d)]
    passed = all(d[0] > 0 and d[1] > d[2] for label, d in diff.items() if label != 'full')
    return dict(arms=labels, limit=n*UNIT, main=labels[main], starts=len(rows), singles=count(single),
                stable=count(stable) if stage == 'ik' else [], triples=count(masks),
                bytes=sums([r[7] for r in rows]), diff=diff, advantage=passed,
                changed=sums([r[10] for r in rows]), max_head=max(max(r[8]) for r in rows))


def run(pilots=LEARNING, starts=STARTS):
    gh.validate(pilots, LEARNING)
    gh.validate(starts, STARTS)
    stats, history = learn(pilots)
    rows, jobs, goals, expected = [], [], [], []
    for seed in starts:
        stage = ('hz', 'ic', 'ig', 'ik')[(seed-STARTS.start)//48]
        n = (3 if seed % 2 == 0 else 8) if stage == 'ik' else 6
        row, heads, tasks, targets = trial(seed, stage, n, stats)
        rows.append(row)
        jobs.append(lab.job(heads, tasks))
        expected.append([h.solve(tasks) for h in heads])
        goals.append(targets)
    answers, replay = lab.restart(jobs)
    gh.require(wire(answers) == wire(expected), 'isolated mismatch')
    for row, goal, actual in zip(rows, goals, answers, strict=True):
        row.append(gp.scores(goal, actual))
    groups = sorted({(r[1], r[2]) for r in rows})
    fees = dict(prior=14, upstream_per_period=384, probes_per_period=24,
                relay_per_period=48, receiver_per_period=24, feedback_pilot_or_first_ik=8)
    return dict(schema='vw-hz-1', lessons=fees, unit=UNIT, words=WORDS, actions=b.ACTIONS, fit=ha.FIT,
                pilot=history, fields=['seed', 'stage', 'slots', 'change', 'host_bytes',
                    'previous', 'plans', 'bytes', 'head_bytes', 'cuts', 'changed', 'routes', 'masks'],
                rows=rows, replay=replay, summary={f'{s}{n}': report(
                    [r for r in rows if r[1:3] == [s, n]]) for s, n in groups})


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('usage: budget11hz.py')
    print(wire(run()).decode())
