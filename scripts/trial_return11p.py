"""Blind, prequential return detection. Segment labels are confined to the evaluator."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
import json
from pathlib import Path
from random import Random

from lineage11p import SEEDS, compare, protected
from trial_return11o import signature
from vibeweights.curriculum11n import items, vocabulary, words
from vibeweights.recall11o import outputs
from vibeweights.return11p import Controller, Familiarity, Patient, Confirmed
from vibeweights.school10 import digest, encode, require

METHODS = ('adaptive', 'random', 'sparse', 'full', 'context', 'current', 'entry', 'neural')
PHASES = ('stock', 'room', 'time', 'sensor', 'stock_again', 'room_again',
          'drift', 'reversed', 'normal', 'time_again')


def streams(seed, previous, period):
    # Reuse the known word vocabulary, exclude earlier test tuples, then sample
    # fresh labelled cases. None are part of the transfer examination.
    rng = Random(f'private-stream/{seed}')
    blocked = {signature(text) for f in range(4) for text, *_ in items(previous, f, 'exam', 384)}
    blocked.update(signature(text) for f in range(4) for text, *_ in items(previous, f, 'exam', 64))
    pools = []
    for family in range(4):
        rows = []
        for example in items(previous, family, 'exam', 1800):
            key = signature(example[0])
            if key not in blocked:
                rows.append(example)
                blocked.add(key)
        rng.shuffle(rows)
        pools.append(rows)
    stable = [[pools[0].pop() for _ in range(period)] for _ in PHASES]
    sizes = []
    for _ in range(5):
        d = rng.randint(-10, 10)
        sizes.extend([period+d, period-d])
    families = [0, 1, 2, 3, 0, 1, 1, 1, 1, 2]
    rotating, altered = [], []
    for name, length, f in zip(PHASES, sizes, families, strict=True):
        phase = []
        changed = 0
        for j in range(length):
            text, a, b = pools[f].pop()
            if name == 'reversed' or (name == 'drift' and rng.random() < (j+1)/length):
                start, size, target = signature(text)
                inverted = int(start-vocabulary(previous)[words(text)[0]]*size <= target)
                changed += inverted != a
                a = inverted
            phase.append((text, a, b))
        rotating.append(phase)
        altered.append(changed)
    return rotating, stable, altered


def restored(obj, memory, identity, step):
    data = dict(id=identity, step=step, selector=obj.state(), memory=vars(memory))
    receipt = digest(data)
    saved = json.loads(encode(data))
    require(digest(saved) == receipt, 'corrupt selector checkpoint')
    other = type(obj).restore(saved['selector'])
    detector = type(memory)()
    vars(detector).update(saved['memory'])
    require(other.state() == obj.state() and vars(detector) == vars(memory), 'selector drift')
    return other, detector, receipt


def process(sequence, current, entry, mode, period, identity, restart):
    if mode in ('entry', 'current', 'neural'):
        keys = {'entry': entry, 'current': current, 'neural': [None, None]}[mode]
        return [(tuple(keys), False, False, False, 0)]*len(sequence), []
    if mode == 'patient':
        c = Patient(current, entry)
    else:
        c = Controller(current, entry, {'sparse': 'full', 'context': 'adaptive'}.get(mode, mode))
    memory = Confirmed() if mode == 'patient' else Familiarity()
    trace, receipts = [], []
    for t, (votes, labels) in enumerate(sequence):
        before = c.choices
        if mode == 'sparse' and (t+1)*6//period == t*6//period:
            r = dict(alarm=False, changed=False, evaluated=0)
        else:
            c.predict(votes)
            r = c.observe(votes, labels)
        recall = mode in ('context', 'patient') and memory.observe(votes, c.choices)
        if recall:
            c.entry = memory.picks[memory.active][:]
        trace.append((before, r['alarm'], recall, r['changed'], r['evaluated']))
        if (t+1) % period == 0:
            other, detector, receipt = restored(c, memory, identity, t+1)
            receipts.append(receipt)
            if restart:
                c, memory = other, detector
    return trace, receipts


def hit(votes, labels, keys):
    return int(tuple(v[k] for v, k in zip(votes, keys)) == labels)


def measure(trace, sequence, lengths):
    hits = [hit(v, labels, r[0]) for (v, labels), r in zip(sequence, trace, strict=True)]
    segments, first, alarms, returns = [], [], [], []
    start = 0
    for length in lengths:
        part = trace[start:start+length]
        segments.append(sum(hits[start:start+length]))
        first.append(sum(hits[start:start+12]))
        alarms.append(next((i for i, t in enumerate(part) if t[1]), None))
        returns.append(next((i for i, t in enumerate(part) if t[2]), None))
        start += length
    costs = sum(r[-1] for r in trace)
    changes, no_gain, recent, early = 0, 0, 0, 0
    for i, (chosen, alarm, recalled, changed, _) in enumerate(trace[:-8]):
        # A local counterfactual: keep either choice fixed for the next eight.
        if changed:
            changes += 1
            new = trace[i+1][0]
            advantage = sum(hit(v, y, new)-hit(v, y, chosen) for v, y in sequence[i+1:i+9])
            no_gain += advantage <= 0
            for old, pick in zip(chosen, new):
                if pick != old and pick is not None:
                    recent += pick >= 34
                    early += pick < 34
    return dict(joint=sum(hits), segments=segments, first12=first, alarms=sum(r[1] for r in trace),
                returns=sum(r[2] for r in trace), delay=alarms, revisit=returns,
                switches=changes, no_gain=no_gain, late_rules=recent, early_rules=early,
                evaluations=costs, decisions=digest(trace))


def evaluate(live, active, groups, identity):
    pupil = live.pupil
    current = [m.selected for m in pupil.methods]
    entry = [m.selected for m in active.methods]
    sequence = [(outputs(pupil, text), (a, b)) for group in groups for text, a, b in group]
    period = len(sequence[0][0][0])
    require(all(len(v) == period for pair, _ in sequence for v in pair), 'unequal archives')
    result = {}
    for method in METHODS:
        key = digest([identity, method, groups])
        trace, checkpoints = process(sequence, current, entry, method, period, key, True)
        if checkpoints:
            expected = process(sequence, current, entry, method, period, key, False)
            require((trace, checkpoints) == expected, 'different continuation')
        report = measure(trace, sequence, list(map(len, groups)))
        if method in ('random', 'adaptive', 'context', 'sparse'):
            require(report['evaluations'] == 12*len(sequence), 'unequal cost')
        report['checkpoints'] = digest(checkpoints) if checkpoints else None
        result[method] = report
    return dict(lengths=list(map(len, groups)), stream=digest(groups), arms=result)


def run(seed, folder, parents=None, records=None):
    with protected(seed, folder, parents, records) as (live, active, previous, proof):
        n = len(live.pupil.methods[0].rules)+1
        changing, stable, altered = streams(seed, previous, n)
        switched = evaluate(live, active, changing, proof['parent'])
        control = evaluate(live, active, stable, proof['parent'])
    return dict(seed=seed, proof=proof, period=n, changed_labels=altered, rotating=switched, stable=control)


def report(rows):
    require([r['seed'] for r in rows] == SEEDS, 'incomplete trial')
    def score(row, mode):
        return row['rotating']['arms'][mode]['joint']
    comparisons = {m: compare(rows, lambda r: score(r, 'adaptive')-score(r, m))
                   for m in METHODS[1:]}
    return dict(protocol='pt11p-return-v1', comparisons=comparisons, rows=rows,
                phases=PHASES, grade_one=False, autonomous_release=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    parser.add_argument('--parents', type=Path)
    parser.add_argument('--records', type=Path)
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    job = partial(run, folder=args.folder, parents=args.parents, records=args.records)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        print(encode(report(list(pool.map(job, SEEDS)))))
