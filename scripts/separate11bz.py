"""Controlled test of factual recall vs using an explicit, contrary premise."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from vibeweights.campus11au import Learner
from vibeweights.separate11bz import probe, ranking, remove, restore

SEEDS = (31800, 81800)
BUDGETS = (16, 32, 64)
N = 96
WIDTH = N + 12


def world(seed):
    rng = np.random.default_rng(seed)
    # Every fact and every conflicting pair occurs equally often.
    pairs = rng.permutation([(i, j) for i in range(4) for j in range(4) if i != j] * 8)
    facts, withheld = pairs.T
    folds = np.empty(N, int)
    for i in range(4):
        folds[facts == i] = rng.permutation(np.arange(24) % 4)
    seen = np.where(np.arange(4)[None, :] != withheld[:, None])[1].reshape(N, 3)
    return facts, withheld, seen, folds


def examples(facts, given):
    """Make observations. Negative given values mean no explicit premise."""
    entities, moves, choice = np.indices((N, 16, given.shape[1])).reshape(3, -1)
    position = given[entities, choice]
    supplied = position >= 0
    first, second = moves // 4, moves % 4
    x = np.zeros((len(entities), WIDTH))
    rows = np.arange(len(x))
    x[rows, entities] = 1.
    x[rows[supplied], N + position[supplied]] = 1.
    x[rows, N + 4 + first] = 1.
    x[rows, N + 8 + second] = 1.
    y = (np.where(supplied, position, facts[entities]) + first + second) % 4
    return x, y


def train(seed, closed, opened, epochs=96):
    x, y = (np.concatenate(pair) for pair in zip(closed, opened))
    model = Learner(WIDTH, 4, seed+200000, hidden=128)
    rng = np.random.default_rng(seed+100000)
    for _ in range(epochs):
        for batch in rng.permutation(len(x)).reshape(-1, 256):
            model.learn(x[batch], y[batch])
    return tuple(model.w)


def hidden(weights, x):
    return np.tanh(x @ weights[0] + weights[1])


def evaluate(weights, closed, held, folds, *, anonymous=False):
    a, b, w, d = weights
    x = np.vstack((closed[0], held[0]))
    if anonymous:
        x[:, :N] = 0
    h = hidden(weights, x)
    scores = h @ w + d
    answers, contrary = np.split(scores.argmax(axis=1), 2)
    zero = np.arange(N)*16
    facts = closed[1][zero]
    # The unlabelled-ID control has exactly four possible explicit inputs per move.
    unknown = held[0].copy()
    unknown[:, :N] = 0
    _, indices = np.unique(unknown, axis=0, return_index=True)
    external = (hidden(weights, unknown[indices]) @ w + d).argmax(1)
    correct = answers == closed[1]
    return dict(recall=int(correct.sum()), direct=int(correct[zero].sum()),
                override=int((contrary == held[1]).sum()), anonymous=int((external == held[1][indices]).sum()),
                probe=probe(h[zero], facts, folds))


def line(seed):
    facts, withheld, seen, folds = world(seed)
    recall = examples(facts, np.full((N, 1), -1))
    explicit = examples(facts, seen)
    weights = train(seed, recall, explicit)
    orders = ranking(hidden(weights, recall[0]).reshape(N, 16, -1),
                     hidden(weights, explicit[0]).reshape(N, 16, 3, -1), weights[2], seed+300000)
    held = examples(facts, withheld[:, None])
    scores = dict(full=evaluate(weights, recall, held, folds),
                  no_id=evaluate(weights, recall, held, folds, anonymous=True))
    for name, order in orders.items():
        for k in BUDGETS:
            body, part = remove(weights, order[:k])
            if any(u.tobytes() != v.tobytes() for u, v in zip(weights, restore(body, part), strict=True)):
                raise AssertionError('restore failed')
            scores[f'{name}_{k}'] = evaluate(body, recall, held, folds)
    return dict(seed=seed, model=sha256(b''.join(p.tobytes() for p in weights)).hexdigest(),
                scores=scores)


def summary(rows, start):
    if [r['seed'] for r in rows] != list(range(start, start+10)):
        raise ValueError('incomplete or duplicated series')
    n = len(rows)
    totals = {name: {metric: sum(r['scores'][name][metric] for r in rows) for metric in s}
              for name, s in rows[0]['scores'].items()}
    limits = dict(recall=N*16*n, direct=N*n, override=N*16*n, anonymous=64*n, probe=N*n)
    full, arm = totals['full'], totals['recall_32']
    donor = all(20*full[m] >= 19*limits[m] for m in ('override', 'recall'))
    behavioral = (all(20*arm[m] >= 19*limits[m] for m in ('override','anonymous'))
                  and all(10*arm[m] <= 3*limits[m] for m in ('recall','direct')))
    probe_signal = 20*arm['probe'] > 7*limits['probe']
    return dict(limits=limits, totals=totals, eligible=donor, behavioral=behavioral,
                probe_signal=probe_signal, passed=donor and behavioral and not probe_signal, rows=rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    results = {}
    for start in SEEDS:
        report = summary([line(seed) for seed in range(start, start+10)], start)
        results[start] = report
        print(start, report['passed'], report['totals']['full'], report['totals']['recall_32'], flush=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as out:
        json.dump(results, out, separators=(',', ':'), allow_nan=False)
        out.write('\n')


if __name__ == '__main__':
    main()
