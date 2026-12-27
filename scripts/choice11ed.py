"""Recompute equal-budget DU selection, late correction and held-out costs."""
import argparse
from collections import Counter
from itertools import permutations
from pathlib import Path
import random

import numpy as np

import choose11dv as dv
import study11du as du
from native11dx import normalize, reserve, score
from vibeweights.triad11du import Head, ORDERS, target
from vibeweights.value11ed import ActionSchool, ARMS


CONTROLS = ('random', 'fixed', 'uncertainty', 'expected')
POLICIES = CONTROLS + ARMS
STAGES = ('clean', 'false', 'corrected', 'withdrawn')


def swap(answer):
    a, b, c = ORDERS[answer]
    return ORDERS.index((b, a, c))


def select(school, offers, teach, seed, policy):
    if policy in CONTROLS:
        return dv.select(school, offers, teach, seed, policy)
    order = list(range(len(offers)))
    random.Random(seed).shuffle(order)
    replies = {i: teach(i) for i in order[:6]}
    for _ in range(12):
        i = school.choose(replies, policy)
        replies[i] = teach(i)
    return replies


def lesson(data, i, answer):
    f = data[i][0]
    a, b, _ = ORDERS[answer]
    return f, f.people[a], f.people[b]


def fit(data, replies):
    return Head.fit([lesson(data, i, replies[i]) for i in sorted(replies)], margin=du.MARGIN)


def teach_run(data, school, offers, seed, policy, faulty):
    actual = {}

    def teach(i):
        if i in actual or len(actual) >= 18:
            raise ArithmeticError('repeated or excess query')
        actual[i] = ORDERS.index(tuple(np.argsort(target(*data[i]))))
        return swap(actual[i]) if faulty and len(actual) == 7 else actual[i]

    replies = select(school, offers, teach, seed, policy)
    if list(replies) != list(actual) or len(actual) != 18:
        raise ArithmeticError('incomplete query log')
    return replies, actual


def revisions(data, faulty, actual):
    early = list(faulty)[6]
    changed = faulty.copy()
    mistaken = fit(data, changed)
    changed[early] = actual[early]
    corrected = fit(data, changed)
    changed.pop(early)
    dropped = fit(data, changed)
    changed[early] = actual[early]
    reference = fit(data, actual).pack()
    if (corrected.pack() != reference or fit(data, changed).pack() != reference
            or len({reference, mistaken.pack(), dropped.pack()}) != 3):
        raise ArithmeticError('failed correction, withdrawal or restoration')
    return mistaken, corrected, dropped


def anchor_changes(data, replies):
    history = dict(list(replies.items())[:6])
    before = fit(data, history)
    counts = Counter(checked=0, blocked=0, changed=0, lost=0, gained=0, delta_cost=0)
    for index, answer in list(replies.items())[6:]:
        after = fit(data, {**history, index: answer})
        for i, label in history.items():
            f = data[i][0]
            expected = f.event(ORDERS[label])
            old, new = before.predict(f), after.predict(f)
            counts['checked'] += 1
            counts['blocked'] += int(f.blocked)
            counts['changed'] += int(old != new)
            counts['lost'] += int(old == expected != new)
            counts['gained'] += int(old != expected == new)
            counts['delta_cost'] += ((1 if new is None else 5 * (new != expected))
                                     - (1 if old is None else 5 * (old != expected)))
        before = after
        history[index] = answer
    return counts, before


def experiment(seeds):
    data = du.material()
    offers = tuple(f.tokens for f, _, _ in data)
    school = ActionSchool(offers, du.MARGIN)
    models = {p: [] for p in POLICIES}
    evidence = {p: Counter() for p in POLICIES}
    logs = []
    for seed in seeds:
        paths = {}
        for policy in POLICIES:
            clean, _ = teach_run(data, school, offers, seed, policy, False)
            faulty, actual = teach_run(data, school, offers, seed, policy, True)
            if list(clean)[:7] != list(faulty)[:7]:
                raise ArithmeticError('fault revealed before seventh reply')
            changes, head = anchor_changes(data, clean)
            stages = (head, *revisions(data, faulty, actual))
            models[policy].append(stages)
            paths[policy] = list(clean)
            counts = evidence[policy]
            counts.update(changes)
            counts['blocked_queries'] += sum(bool(school.blocked[i]) for i in list(clean)[6:])
            counts['fault_changed_order'] += int(list(clean) != list(faulty))
            counts['fault_changed_set'] += int(clean.keys() != faulty.keys())
            logs.append([seed, policy, list(clean.items()), list(faulty.items())])
        if len({tuple(path[:6]) for path in paths.values()}) != 1:
            raise ArithmeticError('unequal starts')
        for policy, path in paths.items():
            evidence[policy]['different_order'] += int(path != paths['value'])
            evidence[policy]['different_set'] += int(set(path) != set(paths['value']))
    return models, dict(trace=du.lab.digest(logs), actions=evidence,
                        blocked=int(school.blocked.sum()), restored=2 * len(logs))


def fresh():
    from holdout11ed import probes
    cases = []
    for verb in ('salutes', 'comforts'):
        for a, b, c in permutations(du.NAMES):
            rows = probes(a, verb, b, c)
            if len(rows) != 24:
                raise ArithmeticError('expected 24 new forms')
            for i, (text, actor, recipient) in enumerate(rows):
                cases.append((None, i, text, (actor, verb, recipient)))
    return cases


def normalize_cases(cases, n):
    forms = {}
    counts = Counter()
    for _, i, text, (actor, verb, recipient) in cases:
        f = du.parse(text, du.NAMES)
        frame = normalize(f)
        event = frame.event((f.people.index(actor), f.people.index(recipient)))
        row = frame, event
        if (actor == recipient or f.verb != verb or f.blocked != frame.blocked
                or forms.setdefault(i, row) != row):
            raise ArithmeticError('inconsistent form or roles')
        counts[i] += 1
    if len(set(f.tokens for f, _ in forms.values())) != n or len(set(counts.values())) != 1:
        raise ArithmeticError('duplicate or missing form')
    return tuple(zip(*(forms[i] for i in range(n)), strict=True))


def summarize(models, frames, gold):
    totals, clean = {}, {}
    for policy, runs in models.items():
        totals[policy] = {}
        clean[policy] = []
        for j, stage in enumerate(STAGES):
            rows = [score([heads[j].predict(f) for f in frames], gold) for heads in runs]
            totals[policy][stage] = {k: sum(row[k] for row in rows)
                                     for k in ('cost', 'correct', 'wrong', 'skipped')}
            if stage == 'clean':
                clean[policy] = [row['cost'] for row in rows]
    paired = {}
    for p in POLICIES:
        diffs = [a-b for a, b in zip(clean['value'], clean[p], strict=True)]
        paired[p] = [sum(d < 0 for d in diffs), diffs.count(0), sum(d > 0 for d in diffs)]
    main = totals['value']['clean']
    improves = all(main['cost'] < totals[p]['clean']['cost']
                   and main['wrong'] <= totals[p]['clean']['wrong'] for p in CONTROLS)
    return dict(forms=len(frames), blocked=sum(f.blocked for f in frames), arms=totals,
                paired=paired, improves=improves, clean_costs=clean)


def study():
    models, meta = experiment(dv.SEEDS)
    known = {f.tokens for f, _, _ in du.material()}
    results = {}
    for label, cases, n in [('first', reserve(False)[1], 12),
                            ('second', reserve(True)[1], 12), ('fresh', fresh(), 24)]:
        frames, gold = normalize_cases(cases, n)
        tokens = {f.tokens for f in frames}
        if known.intersection(tokens):
            raise ArithmeticError('overlapping reserves or teaching forms')
        known.update(tokens)
        results[label] = summarize(models, frames, gold)
    return dict(schema='vw-ed-1', seeds=len(dv.SEEDS), budget=[6, 12], offers=48, **meta,
                results=results, primary=results['fresh']['improves'],
                improves=all(r['improves'] for r in results.values()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('run', 'replay'))
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    du.lab.emit(args.out/'value.json', study(), args.stage == 'replay')
