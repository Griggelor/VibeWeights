"""Reproduce the old console decision and compare two possible safeguards."""
from collections import Counter
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'reason'))
import experiment as e
import fresh
from vibeweights import guard12 as g, reason12 as r


def run():
    pairs = list(fresh.new_pairs())
    if len(set(pairs)) != 192:
        raise ValueError('incomplete exams')
    trials = []
    add = lambda x, y: x+y
    triple = lambda x, y: x+3*y
    for seed in range(10):
        for task, lesson, target in [
            ('clean', triple, triple),
            ('flip_train', triple, triple),
            ('flip_check', triple, triple),
            ('changed', add, triple),
            ('truncated', add, lambda x, y: x%1000+y%1000),
            ('late', add, lambda x, y: x%10**12+y%10**12),
            ('product', lambda x, y: x*y, lambda x, y: x*y),
            ('limited', triple, triple)]:
            def oracle(fn, flip):
                calls = 0
                def vote(a, b, guess):
                    nonlocal calls
                    calls += 1
                    return (str(fn(int(a), int(b))) == guess) ^ (flip and calls == 1)
                return vote
            result = g.teach(None, [], oracle(lesson, task=='flip_train'),
                             review=oracle(target, task=='flip_check'), seed=seed,
                             budget=2 if task=='limited' else 80)
            trials.append((task, seed, result, target))

    for host in e.HOSTS:
        for op, data in e.read(host).items():
            for seed in range(5):
                samples = fresh.split(data['step'], seed)
                prior = [(tuple(map(int, x)), int(y)) for x, y, _ in samples if y is not None]
                fn = add if op=='A' else lambda x, y: 3*x+y
                result = g.teach(e.local(samples), prior, oracle(fn, False),
                                 review=oracle(fn, False), seed=seed, budget=8)
                trials.append((host+'_'+op, seed, result, fn))
    candidates = [result['trace'][-1]['cell'] for _, _, result, _ in trials]
    predictions = e.cold(candidates, pairs)
    report = {}
    for (task, seed, result, fn), answers in zip(trials, predictions, strict=True):
        trace, checks = result['trace'], result['checks']
        actual = [(step['a'], step['b']) for step in trace+checks]
        if len(set(actual)) != len(actual) or set(actual).intersection(pairs):
            raise ValueError('invalid separation')
        correct = sum(str(fn(int(a), int(b))) == y for (a,b),y in zip(pairs, answers, strict=True))
        last = trace[-1]
        unique = last['remaining']==1
        approved = result['status']=='accepted'
        if approved and (not unique or result['cell']!=last['cell'] or len(checks)!=8):
            raise ValueError('illegal promotion')
        report.setdefault(task, []).append(dict(seed=seed, lessons=len(trace), checks=len(checks),
            unique=unique, status=result['status'], proposed=last['cell'], right=correct))
    for task, rows in report.items():
        def count(rows):
            return [sum(r['right']==192 for r in rows), sum(r['right']<192 for r in rows)]
        print(task, count(rows), count([r for r in rows if r['unique']]),
              count([r for r in rows if r['status']=='accepted']),
              sum(r['lessons'] for r in rows),sum(r['checks'] for r in rows),
              dict(Counter(r['status'] for r in rows)))
    return report


if __name__ == '__main__':
    data = r.encode(run()) + b'\n'
    path = Path(__file__).with_name('guard.json')
    if sys.argv[1:] == ['--record']:
        path.write_bytes(data)
    elif data != path.read_bytes():
        raise ValueError('guard replay mismatch')
