"""Read the independently verified JT aggregates. No raw cases or weights."""
import json
from pathlib import Path
import sys


def report(record):
    r = record['results']
    for arm, totals in r['totals'].items():
        print(arm, 'hits', [c['right'] for c in totals], 'new', [c['new'] for c in totals],
              'found', [c['found'] for c in totals])
        print('end', totals[-1])
    for candidate in ('mix30', 'adaptive'):
        runs = [row['arms'][candidate] for row in record['rows']]
        print(candidate, r[candidate]['passed'], 'weighted', [row['weighted'] for row in runs],
              'switches', [row['switches'] for row in runs])
        for a, d in r[candidate]['comparisons'].items():
            print(a, d)
        for arm in ('weighted', 'coverage', 'margin', 'random'):
            print(arm, [s['stages'][-1]['right']-r['arms'][arm]['stages'][-1]['right']
                        for s, r in zip(runs, record['rows'], strict=True)])


if __name__ == '__main__':
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name('jt.json')
    report(json.loads(path.read_bytes()))
