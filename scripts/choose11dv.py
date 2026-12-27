"""Equal-budget lesson choice and replay from sealed local heads."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import random

import numpy as np

from vibeweights.inquiry11dv import School
from vibeweights.triad11du import Frame, Head, ORDERS, target
from native11dx import evaluate, reserve
import study11du as du


POLICIES = ('fixed', 'random', 'stratified', 'uncertainty', 'expected')
STAGES = ('clean', 'false_last', 'withdrawn')
SEEDS = range(32)
PIN = 'ed0dbb8707fffc5f3c5923ca13bcad6c83bafcc8210f20289527dfba505a5aeb'


def select(school, offers, teach, seed, policy):
    if policy not in POLICIES:
        raise ValueError('unknown selection policy')
    order = list(range(len(offers)))
    random.Random(seed).shuffle(order)
    start = tuple(order[:6])
    free = order[6:]
    replies = {i: teach(i) for i in start}
    if policy == 'stratified':
        groups = {}
        for i in free:
            words = offers[i]
            groups.setdefault(words[:words.index('*')].count('#'), []).append(i)
        free = [g[j] for j in range(len(free)) for g in groups.values() if j < len(g)]
    for _ in range(12):
        if policy == 'fixed':
            i = min(free)
        elif policy in ('random', 'stratified'):
            i = free[0]
        else:
            i = school.ask(replies, start, lookahead=policy == 'expected')
        free.remove(i)
        replies[i] = teach(i)
    return replies


def render(offers, replies):
    examples = []
    for i, answer in sorted(replies.items()):
        frame = Frame(('One', 'Two', 'Three'), 'helps', offers[i])
        a, b, _ = ORDERS[answer]
        examples.append((frame, frame.people[a], frame.people[b]))
    return Head.fit(examples, margin=du.MARGIN).pack()


def revisions(offers, replies):
    initial = render(offers, replies)
    changed = replies.copy()
    last = next(reversed(changed))
    a, b, c = ORDERS[changed[last]]
    changed[last] = ORDERS.index((b, a, c))
    mistaken = render(offers, changed)
    changed[last] = replies[last]
    if render(offers, changed) != initial or mistaken == initial:
        raise ArithmeticError('correction failed')
    early = list(changed)[6]
    answer = changed.pop(early)
    dropped = render(offers, changed)
    changed[early] = answer
    if render(offers, changed) != initial or dropped == initial:
        raise ArithmeticError('withdrawal or restoration failed')
    return (initial, mistaken, dropped)


def fit(root):
    data = du.material()
    offers = tuple(e[0].tokens for e in data)
    school = School(offers)
    index = []
    root.mkdir(exist_ok=True)
    for seed in SEEDS:
        for policy in POLICIES:
            calls = []

            def teach(i):
                calls.append(i)
                return ORDERS.index(tuple(np.argsort(target(*data[i]))))

            replies = select(school, offers, teach, seed, policy)
            if calls != list(replies) or len(calls) != 18:
                raise ArithmeticError('teacher budget exceeded')
            pins = []
            for stage, raw in zip(STAGES, revisions(offers, replies), strict=True):
                with (root/f'{seed}-{policy}-{stage}.du').open('xb') as f:
                    f.write(raw)
                pins.append(sha256(raw).hexdigest())
            index.append([seed, policy, calls, pins])
    raw = json.dumps(index, separators=(',', ':')).encode()
    with (root/'index').open('xb') as f:
        f.write(raw)
    print('VWINFO index', sha256(raw).hexdigest(), len(index)*len(STAGES))


def read(root):
    raw = (root/'index').read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError('wrong plan or changed heads')
    return json.loads(raw)


def study(root):
    plans = read(root)
    splits = {label: reserve(i) for i, label in enumerate(('first', 'second'))}
    scores = {label: {policy: {stage: [] for stage in STAGES} for policy in POLICIES}
              for label in splits}
    anchors = {}
    for seed, policy, calls, pins in plans:
        if anchors.setdefault(seed, calls[:6]) != calls[:6]:
            raise ArithmeticError('different starting lessons')
        for stage, pin in zip(STAGES, pins, strict=True):
            model = Head.load(root/f'{seed}-{policy}-{stage}.du', pin)
            for label, (frames, _) in splits.items():
                scores[label][policy][stage].append([model.predict(f) for f in frames])
    # Verify normalized targets on every concrete realization only after prediction.
    results = {}
    for label, (frames, cases) in splits.items():
        gold = {}
        for _, form, text, (a, v, b) in cases:
            f = du.parse(text, du.NAMES)
            event = frames[form].event((f.people.index(a), f.people.index(b)))
            if v != f.verb or gold.setdefault(form, event) != event:
                raise ArithmeticError('inconsistent template targets')
        target_events = [gold[i] for i in range(len(frames))]
        evaluate(frames, cases, dict(reference=target_events))
        results[label] = summarize(scores[label], target_events)
    return dict(schema='vw-dv-1', plan=PIN, seeds=len(anchors), budget=[6, 12],
                offers=48, forms=12, heads=len(plans)*len(STAGES), restored=len(plans)*2,
                results=results, improves=all(r['improves'] for r in results.values()))


def summarize(arms, gold):
    from native11dx import score
    records = {}
    for policy, stages in arms.items():
        measures = {}
        for stage, predictions in stages.items():
            items = [score(row, gold) for row in predictions]
            measures[stage] = {k: sum(r[k] for r in items)
                               for k in ('cost', 'correct', 'wrong', 'skipped')}
            if stage == 'clean':
                measures['per_seed'] = [[r['cost'], r['wrong']] for r in items]
        records[policy] = measures
    main = records['expected']
    others = {p: m for p, m in records.items() if p != 'expected'}
    paired = {}
    for policy, row in others.items():
        diff = [u[0]-v[0] for u, v in zip(main['per_seed'], row['per_seed'], strict=True)]
        paired[policy] = [sum(d < 0 for d in diff), diff.count(0), sum(d > 0 for d in diff)]
    improves = all(main['clean']['cost'] < v['clean']['cost']
                   and main['clean']['wrong'] <= v['clean']['wrong'] for v in others.values())
    return dict(arms=records, paired=paired, improves=improves)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('fit', 'run', 'replay'))
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    if args.stage == 'fit':
        fit(args.out)
    else:
        du.lab.emit(args.out/'choice.json', study(args.out), args.stage == 'replay')
