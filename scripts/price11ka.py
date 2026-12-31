"""Known Banking77 development cases only. See docs/PT11KA_PLAN.md."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys

import numpy as np

from vibeweights import budget11ka as ka

if __package__:
    from . import banking11js as js
else:
    import banking11js as js

FIELDS = ('hits', 'won', 'lost', 'lesson', 'row', 'foreign', 'checks', 'rejected',
          'pairs', 'probes', 'cost16', 'net16', 'late', 'final', 'withdrawn')


def wire(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':')).encode('ascii')


def prepare(seed, train, test):
    if (type(seed) is not int or seed not in range(79000, 79008)
            or len(train) != 77 or len(test) != 77
            or min(map(len, train)) < 25 or min(map(len, test)) < 16):
        raise ValueError('incomplete KA school')
    order = Random(f'ka-order-{seed}').sample(range(77), 77)
    slots = [Random(f'ka-draw-{seed}-{k}').sample(range(len(rows)), 25)
             for k, rows in enumerate(train)]
    groups, choices = [], []
    for start in range(0, 77, 7):
        labels = order[start:start+7]
        bank = np.stack([train[k][slots[k]] for k in labels])
        exams = np.stack([test[k][:16] for k in labels])
        sums = bank[:, :3].sum(axis=1)
        initial = ka.direction(sums)
        giver = ka.direction(bank[:, 3:11].sum(axis=1))
        lessons = []
        for t in range(7):
            perm = Random(f'ka-pool-{seed}-{start}-{t}').sample(range(7), 7)
            pool = bank[perm, 11+t]
            i = ka.choose_lesson(initial, pool)
            choices.append(perm[i])
            lessons.append((pool[i], perm[i]))
        control = bank[:, 18:25].transpose(1, 0, 2).reshape(49, -1)
        panel = exams.reshape(7, 8, 2, -1).transpose(1, 0, 2, 3).reshape(8, 14, -1)
        panel = panel.astype(float)
        baseline = (panel @ initial.T).argmax(axis=2)
        groups.append((sums, giver, lessons, control, panel, baseline))
    return groups, sha256(wire([order, slots, choices])).hexdigest()


def episode(group, fit, delay, lag, price, arm, stamp):
    """Report only after a choice. Delay and lag refer to different channels."""
    start, giver, lessons, control, panel, baseline = group
    sums = start.copy()
    received = np.zeros_like(sums)
    waiting = {}
    bought = []
    total = dict.fromkeys(FIELDS, 0)
    truth = np.arange(7).repeat(2)
    for t in range(7):
        if t in waiting:
            vector, label = waiting.pop(t)
            sums[label] += vector
        origin = (t + int(fit == 'wrong' or (fit == 'mixed' and t % 2))) % 7
        visits = 0

        def inspect():
            nonlocal visits
            visits += 1
            return giver[origin].copy()

        blocks = max(0, t - delay)
        move = ka.decide(arm, price, t, lag, sums, received, control[:7*blocks],
                         np.tile(np.arange(7, dtype=np.int64), blocks), inspect)
        if visits != int(move.checked) or move.action not in ('lesson', 'none', 'row'):
            raise ArithmeticError('unbilled KA action')
        if move.action == 'lesson':
            bought.append(t)
            if lag:
                waiting[t+lag] = lessons[t]
            else:
                vector, label = lessons[t]
                sums[label] += vector
            total['lesson'] += 1
        if move.action == 'row':
            received[t] = giver[origin]
            total['row'] += 1
            total['foreign'] += int(origin != t)
        total['checks'] += visits
        total['rejected'] += visits * (move.action != 'row')
        total['pairs'] += move.pairs
        total['probes'] += move.probes
        total['cost16'] += ka.tariff(move, price)
        weights = ka.head(sums, received)
        answers = (panel[t] @ weights.T).argmax(axis=1)
        good = answers == truth
        was = baseline[t] == truth
        total['hits'] += int(good.sum())
        total['won'] += int((good & ~was).sum())
        total['lost'] += int((~good & was).sum())
        stamp.update(wire([move.action, visits, blocks, move.lesson_delta, move.row_delta]))
        stamp.update(weights.astype('<i2').tobytes())
        stamp.update(answers.astype('u1').tobytes())
    total['net16'] = 16 * total['hits'] - total['cost16']
    total['late'] = len(waiting)
    for vector, label in waiting.values():
        sums[label] += vector
    rebuilt = start.copy()
    for i in bought:
        vector, label = lessons[i]
        rebuilt[label] += vector
    for phase in ('final', 'withdrawn'):
        if phase == 'withdrawn':
            received.fill(0)
        weights = ka.head(sums, received)
        if phase == 'withdrawn' and not np.array_equal(weights, ka.direction(rebuilt)):
            raise ArithmeticError('KA withdrawal left residuals')
        answers = (panel[7] @ weights.T).argmax(axis=1)
        total[phase] = int((answers == truth).sum())
        stamp.update(weights.astype('<i2').tobytes())
        stamp.update(answers.astype('u1').tobytes())
    return [total[k] for k in FIELDS]


def school(seed, train, test):
    groups, split = prepare(seed, train, test)
    cases = []
    for fit in ('mixed', 'right', 'wrong'):
        for delay in (0, 3):
            for lag in (0, 3):
                for price in (1, 4):
                    runs = {}
                    for arm in ka.ARMS:
                        stamp = sha256()
                        rows = [episode(g, fit, delay, lag, price, arm, stamp) for g in groups]
                        runs[arm] = [np.sum(rows, axis=0).tolist(), stamp.hexdigest()]
                    cases.append(dict(fit=fit, delay=delay, lag=lag, price=price, runs=runs))
    return dict(seed=seed, split=split, cases=cases)


def run(directory):
    train, test = js.corpus(directory)
    return dict(schema='vw-price11ka-1', published=0, files=js.FILES, fields=FIELDS,
                schools=[school(i, train, test) for i in range(79000, 79008)])


if __name__ == '__main__':
    if len(sys.argv) > 2:
        raise SystemExit('usage: price11ka.py [BANKING_DIRECTORY]')
    print(wire(run(Path(sys.argv[1]) if len(sys.argv) == 2 else Path.cwd())).decode())
