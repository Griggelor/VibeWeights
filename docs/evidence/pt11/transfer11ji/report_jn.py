"""Aggregate JN evidence and bind clock samples to the actual packed schools."""
import json
from pathlib import Path
from statistics import median
import sys

HERE = Path(__file__).resolve().parent


def clock(doc, times):
    if (times['name'], times['size'], len(times['rows'])) != ('uci', 697, 8):
        raise ValueError('wrong timing group')
    rows = times['rows']
    for i, t in enumerate(rows):
        mixed = doc['rows'][4*i+3]
        arms = mixed['arms']
        if mixed['mode'] != 3 or mixed['seed'] != t['seed'] or t['seed'] != 27724+i:
            raise ValueError('wrong timing school')
        heads = {k: arms[k]['raw'] for k in ('stack', 'sum', 'vote')}
        heads['reduced'] = arms['vote']['head']
        scores = {k: arms[k if k in arms else 'vote']['scores'] for k in (*heads, 'selective')}
        if heads != t['heads'] or scores != t['scores']:
            raise ValueError('timing model changed')
        for field, keys in [('predict_ns', scores), ('unpack_ns', heads)]:
            if set(t[field]) != set(keys) or any(
                    len(v) != 15 or any(type(x) is not int or x <= 0 for x in v)
                    for v in t[field].values()):
                raise ValueError('incomplete clock')
    for field in ('predict_ns', 'unpack_ns'):
        for method in rows[0][field]:
            all_times = [n for row in rows for n in row[field][method]]
            print(field, method, len(all_times), min(all_times), median(all_times), max(all_times))
    print('build ns', median([t['build_four_ns'] for t in rows]))
    for k in ('vote', 'reduced'):
        print('selective wins vs', k, sum(median(t['predict_ns']['selective']) <
                                           median(t['predict_ns'][k]) for t in rows))


def report(doc):
    print(doc['name'], doc['size'], 'per school')
    if len(doc['rows']) != 32:
        raise ValueError('incomplete schools')
    for kind in ('vote', 'review', 'sum', 'stack'):
        records = [row['arms'][kind] for row in doc['rows']]
        print(kind, 'hits per mode', [sum(r['hit'] for r in records[j::4]) for j in range(4)])
        totals = {k: sum(row[k] for row in records) for k in records[0] if type(records[0][k]) is int}
        print(totals)
        if 'reduced' in totals:
            if any(r['rough_flips'] > r['refinements'] or r['refinements'] > doc['size']*45
                   for r in records):
                raise ValueError('invalid fallback')
            print('smaller', sum(r['reduced'] < r['packed'] for r in records),
                  'savings %', round(100*(1-totals['reduced']/totals['packed']), 3),
                  'refine %', round(100*totals['refinements']/(32*45*doc['size']), 3))
    if doc['name'] == 'uci':
        clock(doc, json.loads((HERE/'jn_clock.json').read_bytes()))


if __name__ == '__main__':
    for record in sys.argv[1:] or [HERE/'jn.json', *sorted(HERE.glob('jn_[fk]*.json'))]:
        report(json.loads(Path(record).read_bytes()))
