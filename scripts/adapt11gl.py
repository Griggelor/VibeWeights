"""Paired stable and changing environments. Only delayed, purchased evidence returns."""
from random import Random
import sys

from vibeweights.adapt11gl import ARMS, Learner
from vibeweights.advice11gf import Model
from vibeweights.assess11fa import encode, pin
if __package__:
    from . import advice11gf as gf
else:
    import advice11gf as gf

SEEDS = range(1200, 1232)
VIEWS = ('stable', 'change')


def batch(seed, t, swap):
    rng = Random(f'gl-cases-{seed}-{t}')
    cards, suppliers, outcomes = [], [], []
    for i in range(24):
        truth = rng.random() < .84
        frequent = rng.randrange(2) == 1
        uses = rng.randint(6, 13) if frequent else rng.randint(0, 6)
        c, buy, _ = gf.scene(f'gl-{seed}-{t}-{i}', truth, frequent, swap)
        cards.append(c)
        suppliers.append(buy)
        outcomes.append((truth, uses))
    return tuple(cards), suppliers, outcomes


def order(agents, cards, suppliers):
    plans = {a: m.choose(cards) for a, m in agents.items()}
    replies = {a: gf.execute(cards, suppliers, plan) for a, plan in plans.items()}
    flags = {a: m.flags(zip(cards, plans[a], replies[a])) for a, m in agents.items()}
    return plans, replies, flags


def delta(cards, outcomes, plans, flags, arm):
    # Compare individual applications, including a delayed local answer.
    gained = lost = 0
    for i, (correct, n) in enumerate(outcomes):
        if not correct:
            continue
        # The two intervals are identical across arms, even on odd demand.
        # Full vs half, or opposite half-interval decisions require set differences.
        def intervals(which):
            old, new = flags[which][i]
            return (old if cards[i].delay and plans[which][i] == 2 else new), new
        old, new = intervals('frozen'), intervals(arm)
        for width, earlier, now in zip((n//2, n-n//2), old, new):
            gained += width*int(now and not earlier)
            lost += width*int(earlier and not now)
    return gained, lost


def period(t, begin, end):
    if t < begin:
        return 'prior'
    age = t - (end if t >= end else begin)
    return 'first2' if age < 2 else 'next4' if age < 6 else 'later'


def episode(prior, seed, changing, sections):
    timing = Random(f'gl-change-{seed}')
    begin = timing.randint(5, 9)
    end = begin+timing.randint(9, 13)
    agents = {name: Learner(name, prior) for name in ARMS}
    queue, trace = {}, []
    totals = {a: [0]*12 for a in ARMS}
    for t in range(32):
        for a, rows in queue.pop(t, {}).items():
            agents[a].closed(rows)
        cards, suppliers, outcomes = batch(seed, t, changing and begin <= t < end)
        plans, replies, flags = order(agents, cards, suppliers)
        trace.append([plans, replies, flags])
        queue[t+2] = {}
        section = sections.setdefault(period(t, begin, end), {a: [0]*12 for a in ARMS})
        for a in ARMS:
            records = tuple(gf.settled(cards, plans[a], replies[a], outcomes))
            queue[t+2][a] = records
            result = gf.score(records, agents[a].model, a, overrides=flags[a])
            result.extend(delta(cards, outcomes, plans, flags, a))
            for values in (section[a], totals[a]):
                for i, n in enumerate(result):
                    values[i] += n
    if len(queue) != 2 or any(r[0]-r[10]+r[11] != totals['frozen'][0] for r in totals.values()):
        raise ArithmeticError('misaligned decisions')
    return [seed, begin, end, totals, pin(encode(trace))]


def run(seeds=SEEDS):
    seeds = gf.starts(seeds, SEEDS)
    prior = Model.fit(gf.calibration())
    reports = {}
    for view in VIEWS:
        sections = {}
        rows = [episode(prior, s, view == 'change', sections) for s in seeds]
        reports[view] = dict(rows=rows, periods=sections, summary=gf.summary([r[3] for r in rows], ARMS))
    return dict(schema='vw-gl-1', published=0, calibration=gf.GF_PIN, reports=reports,
                fields=gf.FIELDS+('new_vs_frozen', 'lost_vs_frozen'),
                passed=all(r['summary']['passed'] for r in reports.values()))


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('usage: adapt11gl.py')
    print(encode(run()).decode())
