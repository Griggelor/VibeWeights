"""Delayed active learning on all 77 Banking intents. Hashes and aggregates only."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys

import numpy as np

from vibeweights import batch11jt as jt

if __package__:
    from . import banking11js as js
else:
    import banking11js as js

STEPS = (0, 15, 30, 60, 90)


def split(seed, train):
    if (type(seed) is not int or seed not in range(78100, 78108)
            or len(train) != 77 or any(len(x) < 35 for x in train)):
        raise ValueError('invalid banking school')
    rng = Random(f'jt-{seed}')
    new = sorted(rng.sample(range(77), 25))
    initial, pool = [], []
    for y in range(77):
        draw = rng.sample(range(35), 4 if y in new else 7)
        initial.extend((y, j) for j in draw[4:])
        pool.extend((y, j) for j in draw[:4])
    rng.shuffle(pool)

    def material(rows):
        return np.stack([train[y][i] for y, i in rows]), tuple(y for y, _ in rows)

    return new, material(initial), material(pool)


def teach(arm, initial, pool):
    x, answers = pool
    if len(answers) != len(x) or len(x) != 308 or len(initial[1]) != 156:
        raise ValueError('wrong paid schedule')
    learner = jt.Learner(arm, *initial, x)
    trace, heads = [], [learner.snapshot()]
    for i in range(5, 91, 5):
        ticket = learner.ask()
        labels = tuple(answers[k] for k in ticket.positions)
        learner.settle(ticket, labels)
        trace.append((ticket.mode, ticket.positions, ticket.predictions, labels))
        if i in STEPS:
            heads.append(learner.snapshot())
    return trace, heads


def score(new, run, exam):
    trace, heads = run
    x, truth = exam
    fresh = np.isin(truth, new)
    phases = []
    observed = [v for *_, labels in trace for v in labels]
    forecasts = [v for _, _, predictions, _ in trace for v in predictions]
    for n, head in zip(STEPS, heads, strict=True):
        known = np.flatnonzero(head.any(axis=1))
        predicted = known[(x @ head[known].astype(float).T).argmax(axis=1)]
        hits = predicted == truth
        if n == 0:
            before = hits
        found = len(set(observed[:n]).intersection(new))
        if found != len(known)-52:
            raise ArithmeticError('class activation without lesson')
        phases.append(dict(head=sha256(head.astype('<i2').tobytes()).hexdigest(),
                           prediction=sha256(predicted.astype('u1').tobytes()).hexdigest(),
                           new=int((hits & fresh).sum()), old=int((hits & ~fresh).sum()),
                           lost=int((before & ~hits).sum()), right=int(hits.sum()),
                           found=found, complete=int(found == 25), paid=156+n,
                           paid_hits=sum(a == b for a, b in zip(forecasts[:n], observed[:n], strict=True))))
    modes = [row[0] for row in trace]
    return dict(trace=sha256(json.dumps(trace, separators=(',', ':')).encode()).hexdigest(),
                stages=phases, weighted=modes.count('weighted'),
                switches=sum(a != b for a, b in zip(modes, modes[1:])))


def school(seed, train, test):
    new, initial, pool = split(seed, train)
    runs = {a: teach(a, initial, pool) for a in jt.ARMS}
    if len(test) != 77 or any(len(x) < 32 for x in test):
        raise ValueError('missing JT exam')
    exam = np.concatenate([x[16:32] for x in test]).astype(float), np.repeat(np.arange(77), 16)
    return dict(seed=seed, arms={a: score(new, run, exam) for a, run in runs.items()})


def summarize(rows):
    totals = {}
    for a in jt.ARMS:
        totals[a] = []
        for j in range(len(STEPS)):
            stages = [row['arms'][a]['stages'][j] for row in rows]
            totals[a].append({k: sum(s[k] for s in stages) for k, v in stages[0].items() if type(v) is int})

    def compare(key):
        passed = totals[key][-1]['old'] >= totals['random'][-1]['old']
        results = {}
        for arm in jt.ARMS:
            if key == arm:
                continue
            results[arm] = {}
            for measure in ('new', 'right'):
                values = [r['arms'][key]['stages'][-1][measure]-r['arms'][arm]['stages'][-1][measure]
                          for r in rows]
                win, loss = sum(v > 0 for v in values), sum(v < 0 for v in values)
                rest = sum(sorted(values)[:-2])
                results[arm][measure] = dict(net=sum(values), wins=win, losses=loss, rest=rest)
                passed &= win > loss and rest > 0 and sum(values) > 0
        return dict(passed=passed, comparisons=results)
    return dict(totals=totals, mix30=compare('mix30'), adaptive=compare('adaptive'))


def run(folder):
    train, test = js.corpus(folder)
    rows = [school(seed, train, test) for seed in range(78100, 78108)]
    return dict(schema='vw-batch-jt-1', published=0, steps=STEPS, rows=rows, results=summarize(rows))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('expected Banking77 directory')
    print(json.dumps(run(Path(sys.argv[1])), sort_keys=True, separators=(',', ':')))
