"""Reconstruct all Banking77 choices independently using the JS file reader."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
MODES = 'mix30 mix15 mix60 weighted coverage margin novel random adaptive'.split()
STEPS = [0, 15, 30, 60, 90]


def solve(seed, train, test):
    rng = Random(f'jt-{seed}')
    new = set(rng.sample(list(range(77)), 25))
    initial, samples = [], []
    for k in range(77):
        draw = rng.sample(list(range(35)), 7 if k not in new else 4)
        for j, v in enumerate(draw):
            (samples if j < 4 else initial).append((k, v))
    rng.shuffle(samples)
    all_rows = initial+samples
    x = np.stack([train[k][v] for k, v in all_rows])
    features = x.astype(float)
    gram = np.rint(features@features.T).astype(np.int64)
    exam = np.vstack([v[16:32] for v in test]).astype(float)
    truth = [j//16 for j in range(len(exam))]

    def learner(arm):
        waiting = np.ones(308, bool)
        answers, predictions, stages, events = [], [], [], []
        known = {}
        weights = np.zeros((77, x.shape[1]), dtype=np.int64)
        values = np.full((77, 308), -1, np.int64)
        for i in range(156):
            known.setdefault(all_rows[i][0], []).append(i)
        coverage = np.max(gram[:156, 156:], axis=0)

        def refresh(classes):
            for k in classes:
                vector = x[known[k]].sum(axis=0)
                weights[k] = np.rint(1024*vector/np.sqrt(vector@vector)).astype(np.int64)
            values[classes] = weights[classes].astype(float)@features[156:].T

        refresh(sorted(known))
        for n in range(0, 91, 5):
            if n in STEPS:
                out = weights.astype(float) @ exam.T
                out[[k for k in range(77) if k not in known]] = -1
                votes = out.argmax(axis=0)
                correct = {i for i, label in enumerate(truth) if votes[i] == label}
                if not n:
                    original = correct
                fresh = sum(truth[i] in new for i in correct)
                found = len(new.intersection(known))
                stages.append(dict(head=sha256(weights.astype('<i2').tobytes()).hexdigest(),
                                   prediction=sha256(bytes(votes.tolist())).hexdigest(),
                                   new=fresh, old=len(correct)-fresh, lost=len(original-correct),
                                   right=len(correct), found=found, complete=int(found == 25), paid=n+156,
                                   paid_hits=sum(a == b for a, b in zip(predictions, answers, strict=True))))
            if n == 90:
                break
            mode = arm
            if arm.startswith('mix'):
                mode = 'margin' if n >= int(arm[3:]) else 'weighted'
            if arm == 'adaptive':
                recently_new = (set(answers[-10:])-set(answers[:-10])) & new
                mode = 'margin' if n >= 10 and len(recently_new) < 2 else 'weighted'
            best = values.argmax(axis=0)
            ranked = np.sort(values, axis=0)
            gap = ranked[-1]-ranked[-2]
            positions, forecast = [], []
            for _ in range(5):
                pool = np.flatnonzero(waiting)
                if mode == 'random':
                    i = 0
                elif mode in ('coverage', 'weighted'):
                    potential = gram[pool+156][:, pool+156]
                    inc = np.maximum(coverage[pool, None], potential)-coverage[pool, None]
                    benefit = inc.sum(axis=0) if mode == 'coverage' else np.maximum(0, 1048576-gap[pool])@inc
                    i = benefit.argmax()
                else:
                    i = (gap if mode == 'margin' else coverage)[pool].argmin()
                j = int(pool[i])
                positions.append(j)
                forecast.append(int(best[j]))
                waiting[j] = False
                coverage = np.maximum(coverage, gram[j+156, 156:])
            y = [samples[k][0] for k in positions]
            events.append([mode, positions, forecast, y])
            for j, k in zip(positions, y, strict=True):
                known.setdefault(k, []).append(j+156)
            refresh(sorted(set(y)))
            answers.extend(y)
            predictions.extend(forecast)
        path = [v[0] for v in events]
        encoded = json.dumps(events, separators=(',', ':')).encode()
        return dict(stages=stages, trace=sha256(encoded).hexdigest(), weighted=path.count('weighted'),
                    switches=sum(path[i] != path[i-1] for i in range(1, len(path))))

    return dict(seed=seed, arms={a: learner(a) for a in MODES})


def report(rows):
    totals = {}
    for a in MODES:
        sums = []
        for j in range(5):
            scores = [r['arms'][a]['stages'][j] for r in rows]
            sums.append({k: sum(s[k] for s in scores)
                         for k in ('new', 'old', 'lost', 'right', 'found', 'complete', 'paid', 'paid_hits')})
        totals[a] = sums
    result = dict(totals=totals)
    for candidate in ('mix30', 'adaptive'):
        passed = totals[candidate][-1]['old'] >= totals['random'][-1]['old']
        comparisons = {}
        for arm in MODES:
            if arm == candidate:
                continue
            comparisons[arm] = {}
            for k in ('new', 'right'):
                values = [r['arms'][candidate]['stages'][4][k]-r['arms'][arm]['stages'][4][k] for r in rows]
                wins, losses = sum(v > 0 for v in values), sum(v < 0 for v in values)
                rest = sum(values)-sum(sorted(values, reverse=True)[:2])
                passed &= wins > losses and rest > 0 and sum(values) > 0
                comparisons[arm][k] = dict(net=sum(values), wins=wins, losses=losses, rest=rest)
        result[candidate] = dict(passed=passed, comparisons=comparisons)
    return result


def check(actual, expected):
    canonical = json.dumps(expected, sort_keys=True, separators=(',', ':')).encode()+b'\n'
    if canonical != actual:
        raise ValueError('JT archive mismatch')


def verify(record, folder):
    train, test = runpy.run_path(str(HERE/'verify_js.py'))['corpus'](folder)
    rows = [solve(seed, train, test) for seed in range(78100, 78108)]
    check(record.read_bytes(), dict(schema='vw-batch-jt-1', published=0, steps=STEPS,
                                    rows=rows, results=report(rows)))
    print('JT verified', len(rows), 'schools', len(rows)*90*len(MODES), 'answers')


if __name__ == '__main__':
    args = list(map(Path, sys.argv[1:]))
    if len(args) > 2:
        raise SystemExit('expected [record [Banking77 directory]]')
    verify(args[0] if args else HERE/'jt.json', args[1] if len(args) == 2 else Path.cwd())
