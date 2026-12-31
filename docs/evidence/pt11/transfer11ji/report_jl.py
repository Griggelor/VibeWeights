"""Diagnostic tables from the two separately reconstructed JL records."""
from base64 import b64decode
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
from zlib import decompress

HERE = Path(__file__).resolve().parent


def read(key):
    return json.loads((HERE/f'jl_{key}.json').read_bytes())


def unpack(blob):
    return json.loads(decompress(b64decode(blob, validate=True)))


def ask(data):
    r = data['results']
    print('post', r['calibrated'], {k: v.get('brier_ppm') for k, v in r['post'].items()})
    paid = missing = late = 0
    for name in ('independent', 'copies', 'missing'):
        print(name, r[name]['passed'])
        for arm in data['arms']:
            c = r[name]['totals'][arm]
            print(arm, *(c.get(key) for key in ('paid', 'missing', 'repeat', 'accepted', 'wrong',
                                                'jobs', 'single', 'rare', 'brier_ppm')),
                  r[name]['differences'].get(arm))
            paid += c['paid']
            late += c.get('late', 0)
            missing += c['missing']
    print('contacts', paid, 'late', late, 'missing', missing)
    for level in data['levels']:
        print(level)
        for t in r['phases'][level]:
            print('jobs', [t[k]['jobs'] for k in ('filter', 'if', 'error3', 'jf')],
                  'Brier', [t[k]['brier_ppm'] for k in ('filter', 'all', 'window')])
    for k, name in enumerate(data['levels']):
        totals = Counter()
        for blob in data['blocks']:
            for row in unpack(blob):
                faults, logs = row[-1][k]
                active = logs[0]
                before, after = [int(e[-1], 16) for e in (logs[-1], active)]
                repeat = active[0][0] == active[0][1]
                for i in range(24, 96, 3):
                    a, b = [v >> i & 7 == 7 for v in (before, after)]
                    if a != b:
                        totals[('confirm' if repeat else 'two')+('_won' if b else '_lost')] += 1
                if repeat and faults[0] is None and active[2][0] is not None:
                    totals['second_only'] += 1
        print('IF changes', name, totals)


def reserve(data):
    costs = Counter()
    for name, arms in data['totals'].items():
        for arm, c in arms.items():
            costs.update(c)
            print(name, arm, *(c[key] for key in ('cap', 'early', 'late', 'different', 'right', 'visible', 'rare')))
    print('FT totals', costs)
    for k, scores in data['calibration'].items():
        print('MSE', k, scores['n'], {arm: [round(float(Fraction(*v)/scores['n']), 5) for v in row]
                                      for arm, row in scores['sse'].items()})
    for k in data['differences']:
        print(k, data['differences'][k])
    for split in ('check', 'test'):
        outcomes = {key: Counter() for key in [2, 3]}
        for g, group in enumerate(unpack(data['traces'][split])):
            for i, (cap, _, batch) in enumerate(group):
                f, h = batch[:2] if split == 'check' else [batch[1], batch[0]]
                sums = outcomes[cap]
                sums.update(n=1, held=h[1])
                for name, a, b in zip(('early', 'late'), f[2:], h[2:], strict=True):
                    sums[name+'_visible'] += sum(e[3] for e in b)-sum(e[3] for e in a)
                    sums[name+'_right'] += sum(sum(map(int, e[4][1])) for e in b)-sum(
                        sum(map(int, e[4][1])) for e in a)
                if split == 'test' and h[1]:
                    print('reserved at', 64+g, i, cap)
        print(split, outcomes)


if __name__ == '__main__':
    ask(read('ask'))
    reserve(read('reserve'))
