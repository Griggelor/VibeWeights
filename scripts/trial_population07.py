#!/usr/bin/env python3
"""PT07 population-head rate comparison, with deterministic JSON on stdout.

This is a supervised head micro-experiment, not a SocialPopulation.run episode.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import random
import tempfile

import torch
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import AffineSocialCore, SocialPopulation

SUBJECTS = ('old_a', 'old_b', 'omitted', 'new')
TAUGHT = ('old_a', 'old_b', 'new')
RATES = {'1/1': (1., 1.), '.1/.1': (.1, .1), '.1/1': (.1, 1.), '0/1': (0., 1.)}
BASE = .12
# Overlapping, conflicting synthetic utility boundaries; no subject ID enters a head.
RULES = ((1., .5, -.3, .1), (-.4, 1., .5, -.1),
         (.6, -.8, 1., .05), (-1., .4, .8, -.05))
SESSION = 'population07'
HEADS = (('alpha', ''), ('alpha', 'beta'), ('beta', ''))


def rng(*parts):
    return random.Random(int.from_bytes(hashlib.sha256(':'.join(map(str, parts)).encode()).digest(), 'big'))


def examples(subject, split, seed, count):
    if subject not in SUBJECTS or split not in ('pretrain', 'train', 'held') or type(count) is not int or count < 2 or count % 2:
        raise ValueError('invalid data request')
    r = rng('population07', subject, split, seed)
    rule = RULES[SUBJECTS.index(subject)]
    groups = [[], []]
    while min(map(len, groups)) < count // 2:
        # Bounded impulse, including a common bias coordinate.
        x = tuple(r.uniform(-.45, .45) for _ in range(3)) + (.35,)
        y = int(sum(a*b for a, b in zip(rule, x)) > 0)
        if len(groups[y]) < count // 2:
            groups[y].append((x, 1. if y else -1.))
    rows = groups[0] + groups[1]
    r.shuffle(rows)
    return rows


def open_population(path):
    store = Cooperation(str(path))
    cores = [AffineSocialCore('alpha', [[1.]], [0.]), AffineSocialCore('beta', [[1.]], [0.])]
    return store, SocialPopulation(store, cores, width=4)


def heads(pop):
    return {f'{a}>{b}': pop._head(SESSION, a, b)[0].tolist() for a, b in HEADS}


def update(pop, uid, row, rates):
    if len(rates) != 2 or any(not math.isfinite(r) or not 0 <= r <= 1 for r in rates):
        raise ValueError('rates must be finite multipliers in [0,1]')
    x, reward = row
    if len(x) != 4 or any(not math.isfinite(v) or abs(v) > 1 for v in x) or reward not in (-1., 1.):
        raise ValueError('invalid observation')
    tensor = torch.tensor(x, dtype=torch.float32)
    # Zero rate intentionally skips the write as well as numerical movement.
    for (owner, peer), rate in zip(HEADS[:2], rates):
        if rate:
            pop._update(SESSION, uid, owner, peer, tensor, reward, BASE * rate)


def pretrain(pop, seed, count=60):
    rows = {s: examples(s, 'pretrain', seed, count) for s in SUBJECTS[:3]}
    for repeat in range(2):
        for i in range(count):
            for s in SUBJECTS[:3]:
                update(pop, f'pre-{repeat}-{i}-{s}', rows[s][i], (1., 1.))
    pop.db.commit()


def schedule(seed, order, style, count=120):
    if order not in (0, 1) or style not in ('mixed', 'block') or type(count) is not int or count < 2 or count % 2:
        raise ValueError('invalid schedule')
    seq = TAUGHT if order == 0 else tuple(reversed(TAUGHT))
    rows = {s: examples(s, 'train', seed, count) for s in seq}
    if style == 'block':
        return [(s, row) for s in seq for row in rows[s]]
    return [(s, rows[s][i]) for i in range(count) for s in seq]


def evaluate(weights, data, before=None):
    result = {}
    for subject in SUBJECTS:
        result[subject] = {}
        for head in ('alpha>', 'alpha>beta'):
            predictions = []
            losses = []
            for x, y in data[subject]:
                score = sum(a*b for a, b in zip(weights[head], x))
                predictions.append((score >= 0) == (y > 0))
                losses.append((score-y)**2)
            n = len(predictions)
            metrics = {'accuracy': sum(predictions)/n, 'mse': math.fsum(losses)/n}
            if before is not None:
                prior = before[subject][head]
                metrics.update(lost=sum(a and not b for a,b in zip(prior,predictions))/n,
                               gained=sum(not a and b for a,b in zip(prior,predictions))/n)
            result[subject][head] = metrics
    return result


def predictions(weights, data):
    return {s: {h: [(sum(a*b for a,b in zip(weights[h], x)) >= 0) == (y > 0)
                     for x,y in data[s]] for h in ('alpha>', 'alpha>beta')} for s in SUBJECTS}


def run_arm(path, seed, order, style, rates, count=120):
    store, pop = open_population(path)
    initial = heads(pop)
    data = {s: examples(s, 'held', seed, 80) for s in SUBJECTS}
    baseline = evaluate(initial, data)
    prior = predictions(initial, data)
    rows = schedule(seed, order, style, count)
    last = {}
    midpoint = len(rows)//2
    for i, (subject, row) in enumerate(rows[:midpoint], 1):
        update(pop, f'course-{i}', row, rates)
        last[subject] = i
    pop.db.commit()
    snapshot = heads(pop)
    store.close()
    store, pop = open_population(path)
    if heads(pop) != snapshot:
        raise RuntimeError('head state changed after reopening')
    # Advance a separate SQLite backup by exactly the same observation and compare.
    backup_path = Path(str(path) + '.backup')
    mirror_store, mirror = open_population(backup_path)
    pop.db.backup(mirror_store.db)
    subject, row = rows[midpoint]
    update(pop, f'course-{midpoint+1}', row, rates)
    update(mirror, f'course-{midpoint+1}', row, rates)
    if heads(pop) != heads(mirror):
        raise RuntimeError('continuation differs after reopening')
    mirror_store.close()
    last[subject] = midpoint+1
    for i, (subject, row) in enumerate(rows[midpoint+1:], midpoint+2):
        update(pop, f'course-{i}', row, rates)
        last[subject] = i
    pop.db.commit()
    final = heads(pop)
    store.close()
    if final['beta>'] != initial['beta>'] or (rates[0] == 0 and final['alpha>'] != initial['alpha>']):
        raise RuntimeError('unaddressed or frozen head moved')
    movement = {h: math.sqrt(math.fsum((a-b)**2 for a,b in zip(initial[h], final[h]))) for h in initial}
    return {'baseline': baseline, 'final': evaluate(final, data, prior), 'movement': movement,
            'last_seen': last, 'reopen_and_continue_equal': True,
            'untouched_head_equal': True, 'frozen_activation_equal': rates[0] != 0 or final['alpha>'] == initial['alpha>']}


def cooperation_switch():
    """Frozen real episodes around a controlled, externally supervised partner switch."""
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name, factor in (('normal', 1.), ('slow', .1)):
            store = Cooperation(str(Path(tmp) / (name + '.db')))
            cores = [AffineSocialCore('alpha', [[1.], [0.]], [0., 0.]),
                     AffineSocialCore('beta', [[0.], [.25]], [0., 0.]),
                     AffineSocialCore('gamma', [[0.], [-.25]], [0., 0.])]
            pop = SocialPopulation(store, cores, width=1)
            x = torch.tensor([1.], dtype=torch.float32)
            for i in range(20):
                for owner, peer, reward in (('alpha','',1.), ('alpha','beta',1.), ('alpha','gamma',-1.)):
                    pop._update(SESSION, f'initial-{i}', owner, peer, x, reward, .2)
            store.db.commit()
            def diagnose(uid, target, recall=True):
                def oracle(value):
                    error = sum(abs(a-b) for a,b in zip(value,target))
                    return value == target, max(-1., 1.-error)
                r = pop.run(SESSION, uid, [1.], [1.], oracle, oracle_id='population07-switch',
                            learn=False, recall=recall, member_budget=2)
                return {'members': r['members'], 'verified': r['verified'],
                        'candidate': r['candidate'], 'updates': len(r['updates'])}
            old = diagnose('old', (1., .25))
            for i in range(5):
                pop._update(SESSION, f'switch-{i}', 'alpha', 'beta', x, -1., .2*factor)
                pop._update(SESSION, f'switch-{i}', 'alpha', 'gamma', x, 1., .2*factor)
            store.db.commit()
            switched = diagnose('switched', (1., -.25))
            no_recall = diagnose('no-recall', (1., -.25), False)
            results[name] = {'before': old, 'after': switched, 'without_recall': no_recall}
            store.close()
    return results


def run(seeds=(0, 1, 2), count=120):
    if not seeds or any(type(s) is not int or s < 0 for s in seeds) or len(set(seeds)) != len(seeds):
        raise ValueError('distinct nonnegative seeds required')
    if type(count) is not int or count < 2 or count % 2:
        raise ValueError('even positive training count required')
    records = {}
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for seed in seeds:
            start = root / f'start-{seed}.db'
            store, pop = open_population(start)
            pretrain(pop, seed)
            store.close()
            for order in (0, 1):
                for style in ('mixed', 'block'):
                    for name, rates in RATES.items():
                        path = root / f'{seed}-{order}-{style}-{name.replace("/", "_")}.db'
                        # SQLite backup avoids copying a live database or altering the source.
                        source = Cooperation(str(start))
                        dest = Cooperation(str(path))
                        source.db.backup(dest.db)
                        source.close(); dest.close()
                        records[seed, order, style, name] = run_arm(path, seed, order, style, rates, count)
    def rnd(v): return round(v, 6)
    def mean(v): return math.fsum(v)/len(v)
    summary, paired = {}, {}
    for style in ('mixed', 'block'):
        for name in RATES:
            group = [records[s, o, style, name] for s in seeds for o in (0,1)]
            summary[style+':'+name] = {
                'subjects': {subject: {h: {m: rnd(mean([r['final'][subject][h][m] for r in group]))
                    for m in ('accuracy','mse','lost','gained')} for h in ('alpha>','alpha>beta')} for subject in SUBJECTS},
                'baseline_accuracy': {subject: {h: rnd(mean([r['baseline'][subject][h]['accuracy'] for r in group]))
                    for h in ('alpha>','alpha>beta')} for subject in SUBJECTS},
                'movement': {h: rnd(mean([r['movement'][h] for r in group])) for h in group[0]['movement']},
                'last_seen_ranges': {s: [min(r['last_seen'][s] for r in group), max(r['last_seen'][s] for r in group)] for s in TAUGHT},
                'reopen_and_continue_equal': all(r['reopen_and_continue_equal'] for r in group),
                'untouched_head_equal': all(r['untouched_head_equal'] for r in group),
                'frozen_activation_equal': all(r['frozen_activation_equal'] for r in group)}
        for control in ('1/1', '.1/.1', '0/1'):
            entry = {}
            for subject in SUBJECTS:
                entry[subject] = {}
                for h in ('alpha>', 'alpha>beta'):
                    values = [mean([records[s,o,style,'.1/1']['final'][subject][h]['accuracy'] -
                                    records[s,o,style,control]['final'][subject][h]['accuracy'] for o in (0,1)]) for s in seeds]
                    entry[subject][h] = {'per_seed': [rnd(v) for v in values], 'mean': rnd(mean(values)),
                                         'min': rnd(min(values)), 'max': rnd(max(values))}
            paired[style+':.1/1-'+control] = entry
    return {'protocol': {'seeds': list(seeds), 'orders': 2, 'styles': ['mixed','block'],
                         'train_examples_per_subject': count, 'pretrain_steps': 360,
                         'held_examples_per_subject': 80, 'base_rate': BASE, 'rates': RATES,
                         'groups': ['activation', 'invitation'], 'precision': 'torch.float32',
                         'supervision': 'synthetic local target; no population episode or task oracle',
                         'limitation': 'shared heads across subjects; omitted subject is not an omitted head'},
            'summary': summary, 'paired_accuracy_differences': paired,
            'cooperation_switch': cooperation_switch()}


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    print(json.dumps(run(), sort_keys=True, separators=(',', ':'), allow_nan=False))


if __name__ == '__main__':
    main()
