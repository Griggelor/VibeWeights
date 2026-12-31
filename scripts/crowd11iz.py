"""Blind IS against copies, related donors and unrelated agreement."""
from functools import lru_cache
import json
from math import sumprod
from pathlib import Path
from random import Random
import sys

from vibeweights import crowd11iz as iz
from vibeweights.fused11gm import Head, pin, wire

if __package__:
    from . import source11is as lab
else:
    import source11is as lab

W, s = lab.W, lab.s
SEEDS = range(26648, 26712)
CONDITIONS = ('none', 'one', 'two', 'four', 'bad1', 'bad2', 'bad4', 'pair',
              'copies', 'family', 'aligned', 'hidden')
ARMS = ('guard', 'group', 'unique', 'is', 'own', 'mean', 'mistakes')
BASE = 'e9f43817662336d4ac95a7cf8880d4cc689e0b9d0e5cf07507e7e361ee78bbfa'


def frozen():
    raw = (Path(__file__).resolve().parents[1]/'docs/evidence/pt11/source11is/is.json').read_bytes()
    if pin(raw) != BASE:
        raise ValueError('different IS calibration')
    data = json.loads(raw)
    return s.Model(tuple(data['gates']), tuple(data['motion'])), tuple(data['control'])


@lru_cache(maxsize=256)
def school(seed, w):
    lesson = lab.make(seed, w, 9, 'flat', False, False)
    goal = lesson[3]
    # IS sampled 256 different slots, so their complement has exactly four
    # independent blocks of 64. No exam, initial question or visit can recur.
    used = set(Random(f'is-slots-{seed}-{w}').sample(range(512), 256))
    slots = sorted(set(range(512))-used)
    Random(f'iz-slots-{seed}-{w}').shuffle(slots)
    rng = Random(f'iz-false-{seed}-{w}')
    foreign = [tuple(rng.choice((-1, 1))*rng.randint(1, 7) for _ in goal) for _ in range(4)]
    if len({v for r in (goal, *foreign) for v in (r, tuple(-x for x in r))}) != 10:
        raise ArithmeticError('degenerate rules')

    def axis(k, target):
        inputs = [tuple(2*((v >> j) & 1)-1 for j in range(9)) for v in slots[64*k:64*k+64]]
        return s._total([s._signed(x, y) for x, y in lab.old.signed(inputs, target)], 9)
    rows = {}
    for i in range(4):
        rows['g', i] = axis(i, goal)
        rows['b', i] = axis(i, foreign[i])
        rows['c', i] = axis(i, foreign[1])
    return lesson, rows


def deliveries(rows, mode):
    codes = dict(none='', one='g', two='gg', four='gggg', bad1='gbgg', bad2='gbbg', bad4='bbbb',
                 pair='gb', copies='gbbb', family='gccc', aligned='gggg', hidden='gccc')[mode]
    result = []
    for i, kind in enumerate(codes):
        group = 'shared' if mode in ('family', 'aligned') and i else None
        index = 1 if mode == 'copies' and i else i
        result.append(iz.Delivery(str(i), rows[kind, index], group))
    return tuple(result)


def alternatives(e, offers, model, control):
    primary, groups, rejected = iz.compile_row(e, model, offers)
    grouped = iz.compile_row(e, model, offers, guard=False)[0]
    unique = iz.compile_row(e, model, offers, families=False, guard=False)[0]
    original = e.compile(model)
    if len(offers) == groups and primary != original:
        raise ArithmeticError('changed independent vote')
    seen = tuple((x, y) for x, y in e.events if y is not None)
    own = s.normalized(s._total([s._signed(x, y) for x, y in e.initial], 9))
    for observation in seen:
        own = lab.project(own, observation)
    local = s._total([s._signed(x, y) for x, y in e.initial+seen], 9)
    mean = s._total([s.normalized(q) for q in (local, *(d.row for d in offers))], 9)
    amounts = tuple(1000*int(s._accuracy(q, e.initial+seen) > 0) for _, q in e.sources)
    errors = tuple(sumprod(r, control) for r in e.design(amounts))
    return (primary, grouped, unique, original, own, mean, errors), (groups, rejected)


def sources(items):
    return tuple((d.key, d.row) for d in items)


def withdrawn(agent, offers, initial, visits, extra, end, model):
    added = tuple((x, lab.sign(x, end)) for x in extra)
    for x, label in added:
        ticket = agent.issue(x)
        agent.settle(ticket, ticket.chosen.answer == label)
    rows = []
    for index in (1, 3, 0, 2):
        agent = agent.without(str(index))
        offers = tuple(d for d in offers if d.key != str(index))
        e = agent.evidence()
        row = iz.compile_row(e, model, offers)[0]
        clean, _ = lab.receive(e.word, initial, sources(offers), visits+added)
        if e != clean.evidence() or row != iz.compile_row(clean.evidence(), model, offers)[0]:
            raise ArithmeticError('stale family after removal')
        rows.append(row)
    if rows[-1] != clean.evidence().compile(model):
        raise ArithmeticError('donor persisted')
    return rows


def trial(seed, mode, budget, model, control):
    exams, targets, old, plans, records = {}, {}, {}, [dict() for _ in ARMS], []
    for w in W:
        lesson, rows = school(seed, w)
        initial, _, visits, start, end, _, rare, exam, prior, extra, _ = lesson
        initial = initial[:budget]
        offers = deliveries(rows, mode)
        agent, trace = lab.receive(w, initial, sources(offers), visits)
        weights, counts = alternatives(agent.evidence(), offers, model, control)
        if w == W[0]:
            renamed = tuple(iz.Delivery(str(10-i), d.row, 'new' if d.origin else None)
                            for i, d in reversed(list(enumerate(offers))))
            alternative, _ = lab.receive(w, initial, sources(renamed), visits)
            if iz.compile_row(alternative.evidence(), model, renamed)[0] != weights[0]:
                raise ArithmeticError('order or name dependence')
        for plan, row in zip(plans, weights, strict=True):
            plan[w] = row
        exams[w], targets[w], old[w] = iter(exam+prior), end, start
        # The first activity alone loses its sources. All other rows are frozen.
        if w == W[0] and mode in ('copies', 'family'):
            cuts = withdrawn(agent, offers, initial, visits, extra, end, model)
        records.append((counts, trace))
    if mode in ('copies', 'family'):
        plans.extend({**plans[0], W[0]: row} for row in cuts)
    singles = [w for w in W for _ in range(6)]
    names = singles+[w for omit in W for _ in range(6) for w in W if w != omit]+singles
    tasks = [(w, next(exams[w])) for w in names]
    goals = [lab.sign(x, (old if j >= 96 else targets)[w]) for j, (w, x) in enumerate(tasks)]
    heads = [Head.build(weights) for weights in plans]
    answers = [h.solve(tasks) for h in heads]
    if any(row[j] != answers[0][j] for row in answers[len(ARMS):]
           for j, w in enumerate(names) if w != W[0]):
        raise ArithmeticError('unrelated task changed')
    masks = [format(lab.old.ht.bits(a == b for a, b in zip(row, goals, strict=True)), '030x')
             for row in answers]
    summary = (seed, W.index(rare), [v[0] for v in records], masks, pin(wire((records, plans))))
    return summary, lab.old.ht.gp.lab.job(heads, tasks), answers, plans[0]


def run(seeds=SEEDS):
    model, control = frozen()
    groups = []
    for budget in (6, 2):
        pair = {}
        for mode in CONDITIONS:
            rows, jobs, answers = [], [], []
            for seed in seeds:
                row, job, output, primary = trial(seed, mode, budget, model, control)
                if mode == 'pair':
                    pair[seed] = primary
                if mode == 'copies' and primary != pair[seed]:
                    raise ArithmeticError('copy influenced family')
                rows.append(row)
                jobs.append(job)
                answers.append(output)
            actual, mark = lab.old.ht.gp.lab.restart(jobs)
            if wire(actual) != wire(answers):
                raise ArithmeticError('different standalone output')
            groups.append((budget, mode, rows, mark))
    return dict(schema='vw-crowd-1', published=0, base=BASE, arms=ARMS, groups=groups)


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('unexpected arguments')
    print(wire(run()).decode())
