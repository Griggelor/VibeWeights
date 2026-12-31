"""Descriptive KB totals. Run verify_kb.py separately to check against raw inputs."""
from argparse import ArgumentParser
import json
from pathlib import Path


def report(path):
    doc = json.loads(Path(path).read_bytes())
    print(doc['name'], len(doc['schools']), 'schools x', doc['size'], 'images')
    for split in ['200', '140', '230']:
        runs = [s['splits'][split] for s in doc['schools']]
        print('early', split, 'JR sizes', [r['arms']['jr']['count'] for r in runs])
        for name in ['ten', 'jr', 'full']:
            arms = [r['arms'][name] for r in runs]
            print(name, 'cost uses rounds deploy dots',
                  sum(a['cost'] for a in arms), sum(a['uses'] for a in arms),
                  sum(len(a['steps']) for a in arms),
                  sum(a['after']['bytes'] for a in arms), sum(a['after']['dots'] for a in arms))
            for stage in ['before', 'after', 'single', 'none']:
                local = [a[stage]['2']['hit']-a[stage]['2']['gain']+a[stage]['2']['loss'] for a in arms]
                print(stage, 'local', sum(local), 'width hit gain loss beyond plus minus used WLT against two')
                for width in ['2', '3', '4'] + (['jn'] if name == 'full' and stage in ['before', 'after'] else []):
                    rows = ([r['jn'][stage] for r in runs] if width == 'jn'
                            else [a[stage][width] for a in arms])
                    diffs = [r['hit']-a[stage]['2']['hit'] for r, a in zip(rows, arms, strict=True)]
                    if any(d != r['plus']-r['minus'] or r['hit'] != v+r['gain']-r['loss']
                           for d, r, v in zip(diffs, rows, local, strict=True)):
                        raise ValueError('inconsistent deltas')
                    print(width, *(sum(r[key] for r in rows) for key in
                          ['hit', 'gain', 'loss', 'beyond', 'plus', 'minus', 'used']),
                          sum(d > 0 for d in diffs), sum(d < 0 for d in diffs), diffs.count(0))
        for mode in ['raw', 'reduced']:
            print('JN', mode, 'bytes dots', *(sum(r['jn'][mode][k] for r in runs) for k in ['bytes', 'dots']))
        for width, v in doc['allocation'][split].items():
            print('JR', width, 'actual mean at_least count', v['actual'], v['total']/v['count'],
                  v['at_least'], v['count'])


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('records', type=Path, nargs='*')
    args = parser.parse_args()
    for path in args.records or sorted(Path(__file__).parent.glob('kb*.json')):
        report(path)
