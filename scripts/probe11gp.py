"""One opportunity buys a check, a local label, one foreign row or nothing."""
from dataclasses import replace
from itertools import combinations
from random import Random
from secrets import token_urlsafe
import sys

from vibeweights import fused11gm as gm
from vibeweights.probe11gp import Move, Workshop
from vibeweights.specialists11gh import Expert, Team, dot, pin, wire

if __package__:
    from . import fused11gm as lab
else:
    import fused11gm as lab

gh = lab.gh
WORDS = gh.WORDS
SOURCES = ('A', 'B')
STARTS = range(22384, 22512)
WORLDS = ('aligned', 'independent', 'shared', 'limited')
ARMS = ('start', 'round', 'target', 'matched', 'uniform', 'gh', 'gap', 'once', 'selected')
BUDGET = 10
CODES = (tuple(Move('teach', w) for w in WORDS)
         + tuple(Move(k, w, s) for k in ('check', 'import') for s in SOURCES for w in WORDS)
         + (Move('pass'),))


def materials(seed):
    slots = {w: Random(f'gp-input-{seed}-{w}').sample(range(512), 468) for w in WORDS}
    gh.require(all(len(set(row)) == 468 for row in slots.values()), 'shared observations')
    truth = {w: gh.target(seed, w) for w in WORDS}
    counts = dict(zip(WORDS, Random(f'gp-counts-{seed}').sample((0, 2, 4, 8), 4)))
    demand = dict(zip(WORDS, Random(f'gp-demand-{seed}').sample((12, 16, 20, 24), 4)))
    records = tuple(row for w, n in counts.items() for row in
                    gh.paid(f'gp-own-{seed}-{w}', (w,), truth, slots, 396, n))
    base = Expert.build('local', 'own', dict.fromkeys(WORDS, (0,)*9))
    local = Team.build('site', (), base).learn(records).local
    later = gh.paid(f'gp-later-{seed}', WORDS, truth, slots, 434, 4)
    single = [(w, gh.pattern(index)) for w in WORDS for index in slots[w][438:444]]
    pool = {w: iter(slots[w][444:468]) for w in WORDS}
    triples = [(w, gh.pattern(next(pool[w]))) for leave in WORDS
               for _ in range(24-demand[leave]) for w in WORDS if w != leave]
    return slots, truth, counts, demand, local, later, tuple(single+triples)


def market(seed, world, data):
    if world not in WORLDS:
        raise ValueError('unknown source condition')
    slots, truth, counts = data[:3]
    packets, bad = {}, set()
    for i, source in enumerate(SOURCES):
        donor = dict(truth)
        if world in ('independent', 'shared'):
            wrong = Random(f'gp-flip-{seed}-{i if world == "independent" else 0}').choice(WORDS)
            donor[wrong] = tuple(-value for value in donor[wrong])
            bad.add((source, wrong))
        raw = lab.train_export(seed, 'aligned', slots, donor, i, WORDS)
        for word, values in gm.Head.restore(raw, pin(raw)).weights:
            if world != 'limited' or (i == 0 and counts[word]):
                packets[source, word] = gm.Head.build({word: values}).pack()
    return packets, bad


def apply(state, move, outcome, feature=()):
    stamp = state.approval(move, outcome, feature)
    return state.observe(move, outcome, stamp, feature)


def opportunity(state, move, pool, truth, packets):
    kind, w, s = move.fields()
    if kind == 'pass':
        return apply(state, move, None), 0, None, None
    if kind == 'import':
        raw = packets[s, w]
        return apply(state, move, raw), len(raw), None, None
    # The choice of x precedes the host accessing the target or any donor.
    x = state.question(move, pool)
    actual = int(dot(truth[w], x) < 0)
    if kind == 'teach':
        label = 1-2*actual
        return apply(state, move, (x, label)), 0, (w, x, label), None
    raw = packets[s, w]
    alternative = int(gm.Head.restore(raw, pin(raw)).score(w, x) < 0)
    current = int(state.head().score(w, x) < 0)
    gain = (alternative == actual)-(current == actual)
    return apply(state, move, gain, x), 0, None, gain


def teach(state, lessons):
    for w, x, y in lessons:
        state = apply(state, Move('teach', w), (x, y))
    return state


def verify_removal(state, initial, own):
    raw = state.pack()
    saved = Workshop.restore(raw, pin(raw))
    fresh = Team.build(initial.owner, (), initial.local).learn(own).local
    gh.require(saved.local == fresh, 'lost independent own lessons')
    heads = []
    for key in (row[:2] for row in saved.deliveries):
        cut = saved.withdraw(*key)
        # Keep other purchases and their historical evidence fixed.
        remaining = tuple(row for row in saved.deliveries if row[:2] != key)
        alternate = replace(initial, local=fresh, counts=saved.counts,
                            deliveries=remaining, costs=(sum(r[3] for r in remaining), 0, len(remaining), 0),
                            history=pin(wire(remaining)) if remaining else '')
        gh.require(cut.local == alternate.local and cut.deliveries == alternate.deliveries
                   and cut.head().pack() == alternate.head().pack(), 'damaged surviving row')
        heads.append(cut.head())
    return heads


def branch(data, packets, arm, budget=BUDGET):
    slots, truth, counts, demand, local, later, _ = data
    mode = 'target' if arm in ('matched', 'start') else arm
    state = initial = Workshop.start(token_urlsafe(24), local, counts, tuple(packets), mode)
    path, amounts, own, checks = [], 0, [], []
    before = None
    for t in range(0 if arm == 'start' else budget):
        move = state.choose(demand, budget-t)
        if move.kind == 'import' and before is None:
            before = state.head()
        first = 404+3*t
        pool = tuple(gh.pattern(i) for i in slots[move.word][first:first+3]) if move.word else ()
        state, size, lesson, gain = opportunity(state, move, pool, truth, packets)
        if lesson is not None:
            own.append(lesson)
        if gain is not None:
            checks.append(gain)
        path.append(CODES.index(move))
        amounts += size
    gh.require(sum(state.costs) == len(path), 'unaccounted payment')
    first = state.head()
    after = teach(state, later)
    removed = verify_removal(after, initial, (*own, *later)) if arm == 'selected' else []
    return (first, after.head()), bytes(path).hex(), amounts, before or first, removed, checks


def prepare(seed, world, data):
    packets, bad = market(seed, world, data)
    selected = branch(data, packets, 'selected')
    consumed = sum(code != 20 for code in bytes.fromhex(selected[1]))
    options = [branch(data, packets, arm, consumed if arm == 'matched' else BUDGET)
               for arm in ARMS[:-1]] + [selected]
    heads = [head for result in options for head in result[0]] + [selected[3]]
    paths = [r[1] for r in options]
    gh.require(len(bytes.fromhex(paths[3])) == consumed, 'unmatched controls')
    imports = [CODES[i] for i in bytes.fromhex(paths[-1]) if CODES[i].kind == 'import']
    errors = sum((m.source, m.word) in bad for m in imports)
    row = [seed, world, list(data[2].values()), list(data[3].values()), paths,
           [r[2] for r in options], selected[5], errors]
    return heads, selected[4], row


def scores(goals, plans):
    singles, triples = lab.evaluate(goals, plans)
    return [s+t for s, t in zip(singles, triples, strict=True)]


def summary(rows):
    results = {}
    for world in WORLDS:
        group = [r for r in rows if r[1] == world]
        payments = [sum(1 for r in group for i in bytes.fromhex(r[4][-1]) if CODES[i].kind == k)
                    for k in ('check', 'teach', 'import', 'pass')]
        results[world] = dict(payments=payments, bad=sum(r[7] for r in group))
        for stage, label in enumerate(('purchase', 'later')):
            masks = [[r[8][2*j+stage] for j in range(len(ARMS))] for r in group]
            totals = [[int(v[6:], 16).bit_count() for v in m] for m in masks]
            singles = [[int(v[:6], 16).bit_count() for v in m] for m in masks]
            diffs = {arm: gh.diff([v[-1]-v[i] for v in totals]) for i, arm in enumerate(ARMS[:-1])}
            results[world][label] = dict(triples=list(map(sum, zip(*totals, strict=True))),
                                         singles=list(map(sum, zip(*singles, strict=True))), diffs=diffs,
                                         passed=all(d > 0 and w > l for d, w, l, *_ in diffs.values()))
    return results


def run(starts=STARTS):
    gh.validate(starts, STARTS)
    rows, jobs, plans, cut, expected, groups = [], [], [], [], [], []
    for seed in starts:
        data = materials(seed)
        tasks = data[-1]
        for world in WORLDS:
            heads, removed, row = prepare(seed, world, data)
            rows.append(row)
            jobs.append(lab.job(heads, tasks))
            plans.append([h.solve(tasks) for h in heads])
            cut.append(lab.job(removed, tasks))
            expected.append([h.solve(tasks) for h in removed])
            groups.append(lab.job(heads[-3:-1], tasks))
    answers, digest = lab.restart(jobs)
    alone, separated = lab.restart(groups)
    after, removed = lab.restart(cut)
    gh.require(wire(answers) == wire(plans) and wire(alone) == wire([v[-3:-1] for v in plans])
               and wire(after) == wire(expected), 'changed result after restart')
    for row, (_, tasks), choices in zip(rows, jobs, answers, strict=True):
        truth = {w: gh.target(row[0], w) for w in WORDS}
        goals = [int(dot(truth[w], x) < 0) for w, x in tasks]
        row.append(scores(goals, choices))
    results = summary(rows)
    return dict(schema='vw-gp-1', arms=ARMS, budget=BUDGET, costs=dict(each_donor=792, prior=14, later=16),
                fields=['seed', 'world', 'counts', 'demand', 'moves', 'bytes', 'checks', 'bad', 'masks'],
                rows=rows, summary=results, replay=digest, isolated=separated, removed=removed,
                passed=all(v['purchase']['passed'] for v in results.values()))


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('usage: probe11gp.py')
    print(wire(run()).decode())
