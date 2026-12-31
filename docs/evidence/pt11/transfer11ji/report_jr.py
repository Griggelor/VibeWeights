"""Summarise paid prefixes, cost controls and paired JG comparisons."""
import json
from itertools import permutations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def report(path):
    doc = json.loads(Path(path).read_bytes())
    schools = doc['schools']
    if len(schools) != 8:
        raise ValueError('incomplete panel')
    arms = {k: [s['arms'][k] for s in schools] for k in schools[0]['arms']}
    print(doc['name'], 'answers', 8*doc['size'])
    print('method rows bytes before after gain loss outside')
    stats = {}
    for key, rows in arms.items():
        total = sum(r['cost'] for r in rows)
        counts = [r['count'] for r in rows]
        if total != sum(160*len(r['steps']) for r in rows) + sum(counts)*(
                532 if doc['name'] == 'uci' else 1588):
            raise ValueError('inconsistent wire charges')
        before, after = [[r[stage]['hit'] for r in rows] for stage in ('before', 'after')]
        stats[key] = (total, after)
        print(key, sum(counts), total, sum(before), sum(after),
              *(sum(r['after'][metric] for r in rows) for metric in ('gain', 'loss', 'outside')))
        if key in ('adaptive', 'strict'):
            print('chosen', counts, 'deltas', [[p['delta'] for p in r['steps']] for r in rows])
    # Post-hoc diagnostic. Reassign only the purchased prefix lengths, holding
    # their multiset and all additional transaction headers constant.
    for key in ('adaptive', 'strict'):
        n = tuple(r['count'] for r in arms[key])
        fixed = {size: stats['ranked'+str(size)][1] for size in set(n)}
        actual = sum(stats[key][1])
        if sum(fixed[k][i] for i, k in enumerate(n)) != actual:
            raise ValueError('paid prefix changed')
        alternatives = [sum(fixed[k][i] for i, k in enumerate(p)) for p in set(permutations(n))]
        print('reassigned', key, len(alternatives), min(alternatives),
              sum(alternatives)/len(alternatives), max(alternatives),
              'at least observed', sum(x >= actual for x in alternatives))
    for key, controls in [('ranked10', ('jg', 'cycle10', 'random10')),
                          ('adaptive', [k for k in stats if k not in ('adaptive', 'strict')
                                        and stats[k][0] <= stats['adaptive'][0]])]:
        passed = True
        for other in controls:
            delta = [a-b for a, b in zip(stats[key][1], stats[other][1], strict=True)]
            wins, losses = sum(x > 0 for x in delta), sum(x < 0 for x in delta)
            print(key, other, sum(delta), 'W/D/L', wins, delta.count(0), losses, delta)
            passed = passed and sum(delta) > 0 and (key == 'adaptive' or wins > losses)
        if key == 'adaptive':
            passed = passed and stats[key][0] < stats['ranked45'][0]
        print(key, 'passed', passed)


if __name__ == '__main__':
    for record in sys.argv[1:] or sorted(HERE.glob('jr*.json')):
        report(record)
