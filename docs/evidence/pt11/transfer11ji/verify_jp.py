"""Reconstruct JP independently from the CLINC files. No recipient imports."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
MODES = 'weighted random margin novel coverage weak error'.split()
STEPS = [0, 15, 30, 45]


def solve(topic, seed, train, test):
    rng = Random(f'jp-{topic}-{seed}')
    new = sorted(rng.sample(list(range(15)), 5))
    initial, samples = [], []
    for k in range(15):
        draw = rng.sample(list(range(93)), 11 if k not in new else 8)
        for j, v in enumerate(draw):
            (samples if j < 8 else initial).append((k, v))
    rng.shuffle(samples)
    all_rows = initial+samples
    x = np.stack([train[k][v] for k, v in all_rows])
    features = x.astype(float)
    gram = np.rint(features@features.T).astype(np.int64)
    exam = np.vstack([v[8:16] for v in test]).astype(float)
    truth = [j//8 for j in range(len(exam))]

    def learner(mode):
        seen = list(range(30))
        waiting = np.ones(120, bool)
        positions = []
        answers, predictions, stages = [], [], []
        known = {}
        values = np.full((15, 120), -1, np.int64)
        weights = np.zeros((15, x.shape[1]), dtype=np.int64)
        for i in seen:
            k = all_rows[i][0]
            known.setdefault(k, []).append(i)
        coverage = np.max(gram[:30, 30:], axis=0)

        def refresh(k):
            vector = x[known[k]].sum(axis=0)
            weights[k] = np.rint(1024*vector/np.sqrt(vector@vector)).astype(np.int64)
            values[k] = weights[k].astype(float)@features[30:].T

        for k in known:
            refresh(k)
        for n in range(46):
            if n in STEPS:
                out = weights.astype(float) @ exam.T
                out[[k for k in range(15) if k not in known]] = -1
                votes = out.argmax(axis=0).tolist()
                correct = {i for i, label in enumerate(truth) if votes[i] == label}
                if not n:
                    original = correct
                fresh = sum(truth[i] in new for i in correct)
                found = len(set(new).intersection(known))
                stages.append(dict(head=sha256(weights.astype('<i2').tobytes()).hexdigest(),
                                   prediction=''.join('0123456789abcdef'[k] for k in votes),
                                   new=fresh, old=len(correct)-fresh, lost=len(original-correct),
                                   right=len(correct), found=found, complete=int(found == 5), paid=n+30,
                                   paid_hits=sum(a == b for a, b in zip(predictions, answers, strict=True))))
            if n == 45:
                break
            pool = np.flatnonzero(waiting)
            scores = values[:, pool]
            predicted = scores.argmax(axis=0)
            top = scores.max(axis=0)
            scores[predicted, np.arange(len(pool))] = -1
            gap = top-scores.max(axis=0)
            if mode == 'random':
                i = 0
            elif mode == 'error':
                miss = Counter(a for a, b in zip(predictions, answers, strict=True) if a != b)
                freq = Counter(predictions)
                rates = {k: Fraction(1+miss[k], 2+freq[k]) for k in known}
                i = min(range(len(pool)), key=lambda j: (-rates[predicted[j]], gap[j]))
            elif mode in ('coverage', 'weighted'):
                potential = gram[pool+30][:, pool+30]
                inc = np.maximum(coverage[pool, None], potential)-coverage[pool, None]
                benefit = inc.sum(axis=0) if mode == 'coverage' else np.maximum(0, 1048576-gap)@inc
                i = benefit.argmax()
            else:
                i = dict(margin=gap, novel=coverage[pool], weak=top)[mode].argmin()
            position = int(pool[i])
            positions.append(position)
            predictions.append(int(predicted[i]))
            waiting[position] = False
            row = position+30
            y = all_rows[row][0]
            answers.append(y)
            known.setdefault(y, []).append(row)
            refresh(y)
            coverage = np.maximum(coverage, gram[row, 30:])
        raw = bytes(v for event in zip(positions, predictions, answers, strict=True) for v in event)
        return dict(discovery=[answers.index(y)+1 if y in answers else None for y in new],
                    stages=stages, trace=raw.hex())

    return dict(topic=topic, seed=seed, new=new, arms={a: learner(a) for a in MODES})


def report(rows):
    topics = sorted(set(r['topic'] for r in rows))
    totals, differences = {}, {}
    for a in MODES:
        sums = []
        for j in range(4):
            scores = [r['arms'][a]['stages'][j] for r in rows]
            sums.append({k: sum(s[k] for s in scores)
                         for k in ('new', 'old', 'lost', 'right', 'found', 'complete', 'paid', 'paid_hits')})
        totals[a] = sums
    passed = totals['weighted'][3]['old'] >= totals['random'][3]['old']
    for arm in MODES[1:]:
        differences[arm] = {}
        for k in ('new', 'right'):
            grouped = Counter()
            for row in rows:
                final = row['arms']
                grouped[row['topic']] += final['weighted']['stages'][3][k]-final[arm]['stages'][3][k]
            values = [grouped[t] for t in topics]
            wins, losses = sum(v > 0 for v in values), sum(v < 0 for v in values)
            rest = sum(values)-sum(sorted(values, reverse=True)[:2])
            passed &= wins > losses and rest > 0 and sum(values) > 0
            differences[arm][k] = dict(by_topic=values, net=sum(values), wins=wins, losses=losses, rest=rest)
    return dict(topics=topics, differences=differences, totals=totals, passed=passed)


def check(actual, expected):
    canonical = json.dumps(expected, sort_keys=True, separators=(',', ':')).encode()+b'\n'
    if canonical != actual:
        raise ValueError('JP archive mismatch')


def verify(record, folder):
    data = runpy.run_path(str(HERE/'verify_jo.py'))['corpus'](folder)
    rows = [solve(topic, seed, data['train'][topic], data['test'][topic])
            for topic in sorted(data['train']) for seed in range(78000, 78008)]
    check(record.read_bytes(), dict(schema='vw-active-jp-1', published=0, steps=STEPS,
                                    rows=rows, results=report(rows)))
    print('JP verified', len(rows), 'schools', len(rows)*45*len(MODES), 'answers')


if __name__ == '__main__':
    args = list(map(Path, sys.argv[1:]))
    if len(args) > 2:
        raise SystemExit('expected [record [CLINC150 directory]]')
    verify(args[0] if args else HERE/'jp.json', args[1] if len(args) == 2 else Path.cwd())
