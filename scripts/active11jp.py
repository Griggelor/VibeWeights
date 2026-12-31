"""Pay only for selected CLINC150 requests. Score frozen JP heads afterwards."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys

import numpy as np

from vibeweights import active11jp as jp

if __package__:
    from . import intent11jo as jo
else:
    import intent11jo as jo

STEPS = (0, 15, 30, 45)


def split(topic, seed, train):
    if (type(seed) is not int or seed not in range(78000, 78008)
            or len(train) != 15 or any(len(x) < 93 for x in train)):
        raise ValueError('incomplete school')
    rng = Random(f'jp-{topic}-{seed}')
    new = sorted(rng.sample(range(15), 5))
    initial, pool = [], []
    for y in range(15):
        draw = rng.sample(range(93), 8 if y in new else 11)
        initial.extend((y, j) for j in draw[8:])
        pool.extend((y, j) for j in draw[:8])
    rng.shuffle(pool)

    def material(rows):
        return np.stack([train[y][i] for y, i in rows]), tuple(y for y, _ in rows)

    return new, material(initial), material(pool)


def teach(mode, initial, pool):
    x, answers = pool
    if len(answers) != len(x) or len(x) != 120 or len(initial[1]) != 30:
        raise ValueError('wrong paid schedule')
    learner = jp.Learner(mode, *initial, x)
    trace, heads = [], [learner.snapshot()]
    for i in range(1, STEPS[-1]+1):
        ticket = learner.ask()
        y = answers[ticket.position]
        learner.settle(ticket, y)
        trace.extend((ticket.position, ticket.prediction, y))
        if i in STEPS:
            heads.append(learner.snapshot())
    return bytes(trace), heads


def score(new, run, exam):
    trace, heads = run
    x, truth = exam
    fresh = np.isin(truth, new)
    predictions = [jp.predict(h, x) for h in heads]
    before = predictions[0] == truth
    stages = []
    observed = list(trace[2::3])
    for n, head, predicted in zip(STEPS, heads, predictions, strict=True):
        hits = predicted == truth
        known = len(set(observed[:n]).intersection(new))
        stages.append(dict(head=sha256(head.astype('<i2').tobytes()).hexdigest(),
                           prediction=''.join(format(int(v), 'x') for v in predicted),
                           new=int((hits & fresh).sum()), old=int((hits & ~fresh).sum()),
                           lost=int((before & ~hits).sum()), right=int(hits.sum()),
                           found=known, complete=int(known == 5), paid=30+n,
                           paid_hits=sum(a == b for a, b in zip(trace[1:3*n:3], observed[:n], strict=True))))
    return dict(trace=trace.hex(), stages=stages,
                discovery=[observed.index(y)+1 if y in observed else None for y in new])


def school(topic, seed, train, test):
    new, initial, pool = split(topic, seed, train)
    runs = {a: teach(a, initial, pool) for a in jp.ARMS}
    if len(test) != 15 or any(len(x) < 16 for x in test):
        raise ValueError('missing JP exam')
    exam = np.concatenate([x[8:16] for x in test]), np.repeat(np.arange(15), 8)
    return dict(topic=topic, seed=seed, new=new,
                arms={a: score(new, run, exam) for a, run in runs.items()})


def summarize(rows):
    totals, differences = {}, {}
    for a in jp.ARMS:
        totals[a] = []
        for j in range(len(STEPS)):
            c = Counter()
            for row in rows:
                stage = row['arms'][a]['stages'][j]
                c.update({k: v for k, v in stage.items() if type(v) is int})
            totals[a].append(c)
    topics = sorted({row['topic'] for row in rows})
    passed = totals['weighted'][-1]['old'] >= totals['random'][-1]['old']
    for a in jp.ARMS[1:]:
        differences[a] = {}
        for key in ('new', 'right'):
            values = [sum(r['arms']['weighted']['stages'][-1][key]-r['arms'][a]['stages'][-1][key]
                          for r in rows if r['topic'] == t) for t in topics]
            win, loss = sum(v > 0 for v in values), sum(v < 0 for v in values)
            rest = sum(sorted(values)[:-2])
            differences[a][key] = dict(net=sum(values), wins=win, losses=loss, rest=rest, by_topic=values)
            passed &= win > loss and rest > 0 and sum(values) > 0
    return dict(topics=topics, totals=totals, differences=differences, passed=passed)


def run(folder):
    data = jo.corpus(folder)
    rows = [school(topic, seed, train, data['test'][topic])
            for topic, train in sorted(data['train'].items()) for seed in range(78000, 78008)]
    return dict(schema='vw-active-jp-1', published=0, steps=STEPS, rows=rows, results=summarize(rows))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('expected CLINC150 directory')
    print(json.dumps(run(Path(sys.argv[1])), sort_keys=True, separators=(',', ':')))
