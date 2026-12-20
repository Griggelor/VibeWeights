#!/usr/bin/env python3
"""PT07 isolated learning-rate experiment; stdout is deterministic JSON."""
import argparse
import copy
import hashlib
import json
import math
import random
import sys
import time

BASE_RATE = .08
RATES = {'1/1': (1., 1.), '.1/.1': (.1, .1), '.1/1': (.1, 1.), '0/1': (0., 1.)}
SUBJECTS = ('old_a', 'old_b', 'omitted', 'new')
TAUGHT = ('old_a', 'old_b', 'new')
# Distinct decision boundaries: label means that an independently verified
# partner contribution is useful. A fixed synthetic oracle is not a population.
RULES = ((1., .6, -.35, .1), (-.4, 1., .6, -.1),
         (.5, -.8, 1., .05), (-1., .4, .8, -.05))
WIDTH = 4


def rng(*parts):
    key = ':'.join(map(str, parts)).encode()
    return random.Random(int.from_bytes(hashlib.sha256(key).digest(), 'big'))


def examples(subject, split, count, seed):
    """Independent balanced oracle examples; no tables or memorized IDs."""
    r = rng('data', subject, split, seed)
    rule = RULES[SUBJECTS.index(subject)]
    rows = [[], []]
    while min(map(len, rows)) < count // 2:
        x = [r.uniform(-1., 1.) for _ in range(3)] + [1.]
        label = int(sum(a*b for a, b in zip(rule, x)) > 0.)
        if len(rows[label]) < count // 2:
            rows[label].append((x, label))
    result = rows[0] + rows[1]
    r.shuffle(result)
    return result


def initial(seed):
    r = rng('init', seed)
    return {'shared': [[r.uniform(-.3, .3) for _ in range(4)] for _ in range(WIDTH)],
            'heads': {s: [r.uniform(-.3, .3) for _ in range(WIDTH)] + [0.] for s in SUBJECTS}}


def forward(model, subject, x):
    h = [math.tanh(sum(a*b for a, b in zip(row, x))) for row in model['shared']]
    head = model['heads'][subject]
    z = sum(a*b for a, b in zip(head, h)) + head[-1]
    p = 1. / (1. + math.exp(-max(-40., min(40., z))))
    return h, p


def step(model, subject, row, shared_rate, head_rate):
    x, y = row
    h, p = forward(model, subject, x)
    head = model['heads'][subject]
    error = p-y
    # Both gradients are evaluated at the same pre-update parameter values.
    grad_shared = [[error * head[j] * (1.-h[j]*h[j]) * value for value in x]
                   for j in range(WIDTH)]
    grad_head = [error*value for value in h] + [error]
    rounded = [0, 0]
    for j in range(WIDTH):
        for k in range(4):
            before = model['shared'][j][k]
            delta = BASE_RATE * shared_rate * grad_shared[j][k]
            model['shared'][j][k] -= delta
            rounded[0] += delta != 0. and model['shared'][j][k] == before
    for j in range(WIDTH+1):
        before = head[j]
        delta = BASE_RATE * head_rate * grad_head[j]
        head[j] -= delta
        rounded[1] += delta != 0. and head[j] == before
    return rounded


def evaluate(model, datasets):
    result = {}
    for subject in SUBJECTS:
        losses, correct = [], 0
        for x, y in datasets[subject]:
            _, p = forward(model, subject, x)
            correct += (p >= .5) == bool(y)
            losses.append(-math.log(max(1e-15, p if y else 1.-p)))
        result[subject] = {'accuracy': correct / len(losses), 'loss': math.fsum(losses)/len(losses)}
    return result


def schedule(seed, order_index, style, epoch):
    order = TAUGHT[order_index:] + TAUGHT[:order_index]
    # Each example appears exactly once per epoch in every schedule.
    batches = {s: [(s, row) for row in examples(s, 'train', 200, seed)] for s in TAUGHT}
    if style == 'long':
        return [item for s in order for item in batches[s]]
    if style == 'short':
        return [item for i in range(0, 200, 10) for s in order for item in batches[s][i:i+10]]
    if style == 'mixed':
        rows = [item for s in order for item in batches[s]]
        rng('mix', seed, order_index, epoch).shuffle(rows)
        return rows
    raise ValueError(style)


def pretrain(seed):
    model = initial(seed)
    old = SUBJECTS[:3]
    rows = {s: examples(s, 'pretrain', 200, seed) for s in old}
    # Balanced interleaving; new head is deliberately untouched.
    for _ in range(5):
        for i in range(200):
            for s in old:
                step(model, s, rows[s][i], 1., 1.)
    return model


def distance(a, b):
    shared = math.sqrt(math.fsum((x-y)**2 for ar, br in zip(a['shared'], b['shared']) for x, y in zip(ar, br)))
    heads = {s: math.sqrt(math.fsum((x-y)**2 for x, y in zip(a['heads'][s], b['heads'][s]))) for s in SUBJECTS}
    return {'shared': shared, 'heads': heads}


def trial(start, seed, order, style, rates):
    model = copy.deepcopy(start)
    development = {s: examples(s, 'development', 96, seed) for s in SUBJECTS}
    checks = {'0': evaluate(model, development)}
    last_seen = {}
    rounded = [0, 0]
    for epoch in range(2):
        for i, (subject, row) in enumerate(schedule(seed, order, style, epoch), 1):
            losses = step(model, subject, row, *rates)
            rounded = [a+b for a, b in zip(rounded, losses)]
            last_seen[subject] = epoch*600+i
            n = epoch*600+i
            if n in (300, 600, 1200):
                checks[str(n)] = evaluate(model, development)
    # JSON serialization is the only persistence mechanism in this experiment.
    restored = json.loads(json.dumps(model, sort_keys=True, allow_nan=False))
    final = {s: examples(s, 'final', 96, seed) for s in SUBJECTS}
    final_eval = evaluate(model, final)
    assert final_eval == evaluate(restored, final) and model == restored
    continued = copy.deepcopy(model)
    next_subject, next_row = schedule(seed, order, style, 0)[0]
    step(continued, next_subject, next_row, *rates)
    step(restored, next_subject, next_row, *rates)
    assert continued == restored
    return {'dev': checks, 'final': final_eval, 'movement': distance(start, model),
            'last_seen': last_seen, 'restart_equal': True, 'rounding_losses': rounded,
            'omitted_head_equal': model['heads']['omitted'] == start['heads']['omitted']}


def average(xs):
    return round(math.fsum(xs)/len(xs), 6)


def run():
    rows = {}
    for seed in range(3):
        start = pretrain(seed)
        frozen = json.dumps(start, sort_keys=True)
        for order in range(3):
            for style in ('long', 'short', 'mixed'):
                for name, rates in RATES.items():
                    rows[seed, order, style, name] = trial(start, seed, order, style, rates)
                    assert json.dumps(start, sort_keys=True) == frozen
    summary = {}
    for style in ('long', 'short', 'mixed'):
        for name in RATES:
            group = [rows[seed, order, style, name] for seed in range(3) for order in range(3)]
            def metric(split, subject, key):
                return average([r[split][subject][key] for r in group])
            summary[style + ':' + name] = {
                'final_accuracy': {s: metric('final', s, 'accuracy') for s in SUBJECTS},
                'final_loss': {s: metric('final', s, 'loss') for s in SUBJECTS},
                'dev_accuracy': {t: {s: average([r['dev'][t][s]['accuracy'] for r in group]) for s in SUBJECTS} for t in ('0', '300', '600', '1200')},
                'worst_final_subject_accuracy': average([min(r['final'][s]['accuracy'] for s in SUBJECTS) for r in group]),
                'movement_shared': average([r['movement']['shared'] for r in group]),
                'movement_heads': {s: average([r['movement']['heads'][s] for r in group]) for s in SUBJECTS},
                'restart_all_equal': all(r['restart_equal'] for r in group),
                'rounded_away_updates': [sum(r['rounding_losses'][i] for r in group) for i in range(2)],
                'omitted_heads_unchanged': all(r['omitted_head_equal'] for r in group),
                'last_seen_ranges': {s: [min(r['last_seen'][s] for r in group), max(r['last_seen'][s] for r in group)] for s in TAUGHT}}
        # Paired differences retain their direction and variation across starts/orders.
        for control in ('1/1', '.1/.1', '0/1'):
            pairs = [(rows[seed, order, style, '.1/1'], rows[seed, order, style, control]) for seed in range(3) for order in range(3)]
            diffs = {s: [a['final'][s]['accuracy']-b['final'][s]['accuracy'] for a,b in pairs] for s in SUBJECTS}
            summary[style + ':paired:.1/1-' + control] = {s: {'mean': average(v), 'min': round(min(v), 6), 'max': round(max(v), 6)} for s,v in diffs.items()}
    return {'protocol': {'seeds': 3, 'orders': 3, 'base_rate': BASE_RATE, 'steps': 1200,
                         'examples_per_subject': 400, 'pretrain_steps': 3000,
                         'rates': RATES, 'precision': 'Python float (binary64)',
                         'development_target_accuracy': .75, 'equivalence_tolerance': .05},
            'summary': summary}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--timing', action='store_true', help='report elapsed wall seconds separately on stderr')
    args = parser.parse_args()
    started = time.perf_counter()
    result = run()
    print(json.dumps(result, sort_keys=True, separators=(',', ':'), allow_nan=False))
    if args.timing:
        print(json.dumps({'elapsed_seconds': round(time.perf_counter()-started, 3)}), file=sys.stderr)


if __name__ == '__main__':
    main()
