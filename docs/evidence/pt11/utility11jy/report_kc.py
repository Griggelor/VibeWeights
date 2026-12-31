"""Recount decisions from the canonical KC record. No training data required."""
import json
from pathlib import Path
import sys


def summarize(steps):
    if len(steps) != 13:
        raise ValueError('incomplete sequence')
    correct = []
    for step in steps:
        predictions = step['answers']
        if (len(predictions) != 1232
                or any(type(x) is not int or not 0 <= x < 77 for x in predictions)):
            raise ValueError('invalid answers')
        correct.append({k for k, x in enumerate(predictions) if x == k//16})
    early = correct[0] - correct[2]
    totals = []
    for i, stage in enumerate(steps):
        parent = stage['parent']
        now = correct[i]
        before = correct[parent] if parent is not None else now
        gain, loss = len(now-before), len(before-now)
        totals.append([len(now), gain, loss, *(gain-cost*loss for cost in (1, 2, 4, 5)),
                       len(early-now) if i >= 2 else 0,
                       len(early & (before-now)) if i > 2 else 0])
    return totals


def report(data):
    schools = data['schools']
    results = [summarize(s['steps']) for s in schools]
    for name, rows in [(str(s['seed']), r) for s, r in zip(schools, results, strict=True)] + [
            ('all', [[sum(column) for column in zip(*stage, strict=True)]
                     for stage in zip(*results, strict=True)])]:
        print(name, 'step parent active hits gains losses net1 net2 net4 net5 early_still_wrong early_relapse')
        for index, (step, values) in enumerate(zip(schools[0]['steps'], rows, strict=True)):
            print(name, index, step['parent'], '+'.join(step['active']), *values)
    for old, new in ((0, 2), (8, 6), (0, 4), (0, 12)):
        if schools[0]['steps'][old]['active'][0] != schools[0]['steps'][new]['active'][0]:
            raise ValueError('comparison requires equivalent local training')
        gains = losses = 0
        for school in schools:
            left, right = (school['steps'][i]['answers'] for i in (old, new))
            for k, (a, b) in enumerate(zip(left, right, strict=True)):
                gains += a != k//16 and b == k//16
                losses += a == k//16 and b != k//16
        print('matched local', old, new, 'gains', gains, 'losses', losses, 'net',
              *(gains-c*losses for c in (1, 2, 4, 5)))
    for field in ('revision_bytes', 'deploy_bytes'):
        sizes = [step[field] for s in schools for step in s['steps']]
        print(field, min(sizes), max(sizes))
    print('packages', sorted({x['size'] for s in schools for x in s['packages'].values()}))
    print('rejected_copies', sum(s['rejected_copies'] for s in schools))


if __name__ == '__main__':
    report(json.loads(Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).with_name('kc.json')).read_bytes()))
