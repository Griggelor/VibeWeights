"""Hidden changes in outcome visibility, usage or source quality on paired GF cases."""
from random import Random
import sys

from vibeweights.advice11gf import Model
from vibeweights.assess11fa import encode, pin
from vibeweights.signals11gr import ARMS, Tracker
if __package__:
    from . import adapt11gl as gl
else:
    import adapt11gl as gl

gf = gl.gf
SEEDS = range(1232, 1256)
VIEWS = ('stable', 'quality', 'demand', 'visibility', 'combined')


def batch(seed, t, change):
    rng = Random(f'gr-data-{seed}-{t}')
    cards, suppliers, outcomes, feedback = [], [], [], []
    for i in range(12):
        truth = rng.random() < .84
        hot = rng.randrange(2) == 1
        uses = rng.randrange(7)+6*(hot ^ (change in ('demand', 'combined')))
        known = rng.random() < (.15 if change in ('visibility', 'combined') else .875)
        c, buy, _ = gf.scene(f'gr-{seed}-{t}-{i}', truth, hot, change in ('quality', 'combined'))
        cards.append(c)
        suppliers.append(buy)
        outcomes.append((truth, uses))
        feedback.append((truth if known else None, uses))
    return tuple(cards), suppliers, outcomes, tuple(feedback)


def add(values, increments):
    if len(values) != len(increments):
        raise ValueError('invalid measure')
    for j, n in enumerate(increments):
        values[j] += n


def episode(seed, view, prior, diagnostics):
    if view not in VIEWS:
        raise ValueError('unknown experiment')
    timing = Random(f'gr-switch-{seed}')
    begin = timing.randint(5, 8)
    end = begin+timing.randint(8, 11)
    agents = {a: Tracker('receiver', prior, a) for a in ARMS}
    totals = {a: [0]*12 for a in ARMS}
    queue, trace = {}, []
    for t in range(24):
        if t in queue:
            keys, feedback = queue.pop(t)
            for a, learner in agents.items():
                add(diagnostics['errors'][a], learner.settle(keys[a], feedback))
        active = begin <= t < end
        cards, sources, outcomes, reports = batch(seed, t, view if active else 'stable')
        plans = {a: agent.plan(cards) for a, agent in agents.items()}
        replies = {a: gf.execute(cards, sources, orders) for a, orders in plans.items()}
        flags, keys, choices = {}, {}, {}
        for a, agent in agents.items():
            rows = tuple(zip(cards, plans[a], replies[a], strict=True))
            ticket, flags[a] = agent.issue(rows)
            keys[a], choices[a] = ticket.key, ticket.chosen
        queue[t+2] = keys, reports
        trace.append((plans, replies, flags, choices))
        stage = 'change' if active else 'before' if t < begin else 'after'
        for j, k in enumerate(choices['separate']):
            diagnostics['modes'][stage][j][k] += 1
        for a in ARMS:
            records = gf.settled(cards, plans[a], replies[a], outcomes)
            measures = gf.score(records, prior, a, overrides=flags[a])
            measures.extend(gl.delta(cards, outcomes, plans, flags, a))
            add(totals[a], measures)
    if any(r[0]-r[10]+r[11] != totals['frozen'][0] for r in totals.values()):
        raise ArithmeticError('mismatched application sets')
    return [seed, begin, end, totals, pin(encode(trace))]


def run(seeds=SEEDS):
    seeds = gf.starts(seeds, SEEDS)
    prior = Model.fit(gf.calibration())
    reports = {}
    for view in VIEWS:
        diagnostics = dict(errors={a: [0]*5 for a in ARMS},
                           modes={s: [[0]*3 for _ in range(3)] for s in ('before', 'change', 'after')})
        cases = [episode(s, view, prior, diagnostics) for s in seeds]
        reports[view] = dict(rows=cases, **diagnostics, summary=gf.summary([r[3] for r in cases], ARMS))
    return dict(schema='vw-gr-1', published=0, calibration=gf.GF_PIN, reports=reports,
                fields=gf.FIELDS+('new_vs_frozen', 'lost_vs_frozen'),
                passed=all(v['summary']['passed'] for v in reports.values()))


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('usage: signals11gr.py')
    print(encode(run()).decode())
