"""Aggregate already verified PT11JM records. Positive differences favour the first arm."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ALL = ('learn2', 'fixed2', 'learn3', 'fixed3', 'general', 'all45', 'ranked', 'sparse', 'matched')
COLUMNS = ('before', 'late_hit', 'hit', 'single', 'gain', 'loss', 'outside', 'missed', 'failed',
           'routes', 'tied', 'bought', 'kept', 'transfer', 'bytes')


def arm_rows(doc, mode, arm, policy):
    for school in doc['schools']:
        base = school['after']
        source = school['arms'][arm]
        condition = source['conditions'][mode]
        after = condition[policy]['after']
        spent = (source['offer'] + source['request'])*(2 if mode == 'clean' else 3)
        count, rem = divmod(after['bytes'] - base['bytes'], (base['bytes']-40)//10 + 3)
        if (rem or count < 0 or count > len(source['tasks']) or spent != condition['transfer']
                or base['hit'] + after['gain'] - after['loss'] != after['hit']
                or sum(after['errors']) + after['hit'] != doc['size']
                or sum(after[k] for k in ('gain', 'outside', 'missed', 'failed')) + base['hit']
                != doc['size'] or condition['none'] != base['head']):
            raise ValueError('inconsistent record')
        yield dict(after, before=condition['before']['hit'], late_hit=condition['late_hit'],
                   single=condition[policy]['single']['hit'], transfer=spent, kept=count,
                   bought=len(source['tasks']))


def report(path):
    doc = json.loads(Path(path).read_bytes())
    schools = doc['schools']
    if len(schools) != 8:
        raise ValueError('incomplete panel')
    print(doc['name'], 'n', 8*doc['size'], 'deployments', sum(s['distinct'] for s in schools))
    print('local', sum(s['before']['hit'] for s in schools), sum(s['after']['hit'] for s in schools))
    print('sparse orders', [len(s['arms']['sparse']['tasks']) for s in schools])
    for mode in ('clean', 'near'):
        arms = {a: list(arm_rows(doc, mode, a, 'all')) for a in ALL}
        for a in ('learn2', 'ranked', 'sparse'):
            arms[a+'+'] = list(arm_rows(doc, mode, a, 'guard'))
        arms['global'] = list(arm_rows(doc, mode, 'sparse', 'global'))
        print(mode, *COLUMNS)
        for arm, rows in arms.items():
            print(arm, *(sum(row[c] for row in rows) for c in COLUMNS))
        arms['local'] = [s['after'] for s in schools]
        print('learn2 class errors', [sum(r['errors'][i] for r in arms['learn2']) for i in range(10)])

        def paired(a, b):
            deltas = [r['hit'] - s['hit'] for r, s in zip(arms[a], arms[b], strict=True)]
            wins, losses = sum(v > 0 for v in deltas), sum(v < 0 for v in deltas)
            print(a, b, sum(deltas), 'W/D/L', wins, deltas.count(0), losses, deltas)
            return sum(deltas) > 0 and wins > losses

        print('primary', all([paired('learn2', b) for b in
                              ('local', 'fixed2', 'learn3', 'fixed3', 'general')]))
        for arm in ('learn2', 'ranked', 'sparse'):
            paired(arm+'+', arm)
        for a, b in [('ranked', 'learn2'), ('sparse', 'ranked'), ('sparse', 'matched'),
                     ('sparse+', 'global'), ('all45', 'learn2')]:
            paired(a, b)


if __name__ == '__main__':
    for record in sys.argv[1:] or sorted(HERE.glob('jm*.json')):
        report(record)
