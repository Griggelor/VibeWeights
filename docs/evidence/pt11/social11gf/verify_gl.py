"""Reconstruct every private feedback stream from the GF calibration and GL seeds."""
from collections import Counter
from fractions import Fraction as F
import json
from pathlib import Path
from random import Random
import runpy

gf = runpy.run_path(str(Path(__file__).with_name('verify_gf.py')))
digest, wire = gf['digest'], gf['wire']
PIN = 'cca9cd181b13138dec824b482970044e2b399a1f953c0fab1e67934051310f57'
ARMS = ('fading', 'frozen', 'cumulative', 'window', 'simple', 'free')


def simple(history, cards):
    past = [row for group in history[-4:] for row in group]
    correct = [8]*4
    observed = [10]*4
    attempts = [5]*2
    for card, a, r, ok, _ in past:
        if a:
            attempts[a-1] += 1
        for i, v in enumerate([*card[0], r if a == 1 else 0, r if a == 2 else 0]):
            if v:
                correct[i] += (v > 0) == ok
                observed[i] += 1
    chance = [F(n, d) for n, d in zip(correct, observed)]
    demand = F(12+sum(row[-1] for row in past), 2+len(past))
    prior = F(1+sum(row[-2] for row in past), 2+len(past))
    values, decisions = [], []
    for c in cards:
        p = prior
        for a, signal in zip(chance, c[0]):
            if signal:
                x = a if signal == 1 else 1-a
                p = x*p/(x*p+(1-x)*(1-p))
        base = 5*p-4
        votes = {0: {0: base >= 0}}
        row = []
        for a in ((1, 2) if c[4] else (1,)):
            q = chance[a+1]
            positive = p*q-4*(1-p)*(1-q)
            negative = base-positive
            votes[a] = {0: base >= 0, 1: positive >= 0, -1: negative >= 0}
            extra = max(0, positive)+max(0, negative)-max(0, base)
            extra *= demand*F(observed[a+1]-6, attempts[a-1])
            row.append((a, round(10**6*(extra/(2 if a == 2 and c[5] else 1)-c[a+2]))))
        values.append(row)
        decisions.append(votes)
    return values, decisions


def calculate(arm, model, history, cards, responses):
    if arm == 'simple':
        values, decisions = simple(history, cards)
    else:
        values, decisions = [], []
        for c in cards:
            results = {a: gf['value'](model, c, a) for a in (1, 2) if c[2+a]}
            values.append([(a, value[0]) for a, value in results.items()])
            decisions.append({0: {0: results[1][1][0]}, **{a: v[1] for a, v in results.items()}})
    order = [0]*24 if arm == 'free' else gf['optimize'](cards, values, False, 24)
    replies = [r[a] for a, r in zip(order, responses)]
    flags = [(s[0][0], s[a][r]) for s, a, r in zip(decisions, order, replies)]
    return order, replies, flags


def observed(prior, past, arm):
    model = prior.copy()
    factors = {'fading': [32, 24, 18, 14, 10, 8, 6, 4, 3, 2, 1],
               'window': [32]*4, 'cumulative': [4]*len(past)}.get(arm, [])
    for f, recent in zip(factors, reversed(past)):
        for k, v in recent.items():
            model[k] += v*f
    return model


def replay(seed, swap, prior, parts):
    timing = Random(f'gl-change-{seed}')
    begin = timing.randint(5, 9)
    end = begin+timing.randint(9, 13)
    sums = {a: [0]*12 for a in ARMS}
    history = {a: [] for a in ARMS}
    counts = {a: [] for a in ARMS}
    trace = []
    for t in range(32):
        rng = Random(f'gl-cases-{seed}-{t}')
        cards, responses, labels = [], [], []
        for i in range(24):
            y, frequent = rng.random() < .84, bool(rng.randrange(2))
            uses = rng.randint(6, 13) if frequent else rng.randint(0, 6)
            c, reply, *_ = gf['draw'](f'gl-{seed}-{t}-{i}', y, frequent, swap and begin <= t < end)
            cards.append(c)
            labels.append((y, uses))
            responses.append(reply)
        plans, paid, flags, active = {}, {}, {}, {}
        cutoff = max(0, t-1)
        for arm in ARMS:
            model = observed(prior, counts[arm][:cutoff], arm)
            plan, replies, out = calculate(arm, model, history[arm][:cutoff], cards, responses)
            plans[arm], paid[arm], flags[arm] = plan, replies, out
            rows = [(c, a, r, y, n) for c, a, r, (y, n) in zip(cards, plan, replies, labels)]
            history[arm].append(rows)
            counts[arm].append(gf['estimate'](rows))
            active[arm] = {(i, j) for i, (c, a, _, truth, n) in enumerate(rows)
                           for j in range(n) if truth and out[i][int(not (c[5] and a == 2 and j < n//2))]}
        trace.append((plans, paid, flags))
        age = t - (end if t >= end else begin)
        period = 'prior' if age < 0 else 'first2' if age < 2 else 'next4' if age < 6 else 'later'
        section = parts.setdefault(period, {a: [0]*12 for a in ARMS})
        for a in ARMS:
            row = gf['tally'](cards, labels, plans[a], paid[a], flags[a])
            row.extend([len(active[a]-active['frozen']), len(active['frozen']-active[a])])
            for target in (section, sums):
                target[a] = [x+y for x, y in zip(target[a], row)]
    return [seed, begin, end, sums, digest(wire(trace))]


def verify():
    raw = Path(__file__).with_name('adapt11gl.json').read_bytes()
    source = Path(__file__).with_name('advice11gf.json').read_bytes()
    if digest(source) != gf['PIN'] or digest(raw) != PIN:
        raise ValueError('unexpected GF or GL input')
    rows = json.loads(source)['training']
    prior = gf['estimate']([((tuple(c[0]), *c[1:]), *values) for c, *values in rows])
    reports = {}
    for view in ('stable', 'change'):
        parts = {}
        series = [replay(s, view == 'change', prior, parts) for s in range(1200, 1232)]
        summary = gf['summary']([row[3] for row in series], ARMS)
        reports[view] = dict(rows=series, periods=parts, summary=summary)
    result = dict(schema='vw-gl-1', published=0, calibration=gf['PIN'], reports=reports,
                  fields=gf['FIELDS']+('new_vs_frozen', 'lost_vs_frozen'),
                  passed=all(r['summary']['passed'] for r in reports.values()))
    if wire(result)+b'\n' != raw:
        raise ValueError('mismatched GL trial')
    print('GL agreement on all 294912 choices, delayed feedback streams, answer sets and summaries')


if __name__ == '__main__':
    verify()
