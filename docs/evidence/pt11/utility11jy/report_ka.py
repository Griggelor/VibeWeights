"""Aggregate the verified PT11KA record. All money in sixteenths of one hit."""
import json
from pathlib import Path
import sys


def report(record):
    if [s['seed'] for s in record['schools']] != list(range(79000, 79008)):
        raise ValueError('incomplete KA schools')
    keys = ('fit', 'delay', 'lag', 'price')
    output = []
    for group in zip(*(s['cases'] for s in record['schools']), strict=True):
        row = {k: group[0][k] for k in keys}
        runs = {}
        for case in group:
            if any(row[k] != case[k] for k in keys):
                raise ValueError('unpaired KA condition')
            samples = {}
            for arm, (values, _) in case['runs'].items():
                samples[arm] = dict(zip(record['fields'], values, strict=True))
            for arm, r in samples.items():
                if (r['hits'] != samples['none']['hits'] + r['won'] - r['lost']
                        or r['cost16'] != row['price'] * (4*(r['lesson'] + r['row']) + r['checks'])
                        or r['net16'] != r['hits']*16 - r['cost16']):
                    raise ValueError('unbalanced KA ledger')
                runs.setdefault(arm, []).append(r)
        for arm, results in runs.items():
            summary = {k: sum(r[k] for r in results) for k in record['fields']}
            diff = [a['net16'] - b['net16'] for a, b in zip(runs['value'], results, strict=True)]
            summary.update(value_wins=sum(d > 0 for d in diff), value_losses=sum(d < 0 for d in diff),
                           value_delta16=sum(diff), value_trim16=sum(sorted(diff)[:-2]))
            row[arm] = summary
        output.append(row)
    if len(output) != 24:
        raise ValueError('incomplete KA conditions')
    return output


if __name__ == '__main__':
    if len(sys.argv) > 2:
        raise SystemExit('usage: report_ka.py [RECORD]')
    path = Path(sys.argv[1]) if len(sys.argv) == 2 else Path(__file__).with_name('ka.json')
    print(json.dumps(report(json.loads(path.read_bytes())), separators=(',', ':'), sort_keys=True))
