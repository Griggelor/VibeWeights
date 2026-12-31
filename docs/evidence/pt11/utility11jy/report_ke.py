"""Descriptive KE totals and school comparisons from canonical records."""
from argparse import ArgumentParser
import json
from pathlib import Path


def report(path):
    doc = json.loads(Path(path).read_bytes())
    schools = doc['schools']
    print(doc['name'], len(schools), 'schools x', doc['size'], 'images')
    print('cost uses dots comparisons', sum(s['cost'] for s in schools), sum(s['uses'] for s in schools),
          sum(s['fit']['dots'] for s in schools), sum(s['fit']['comparisons'] for s in schools))
    print('selected consent / plain', *[s['fit']['selected'] for s in schools])
    for stage in ['before', 'after', 'single', 'none']:
        runs = [s[stage] for s in schools]
        print(stage, 'bytes kb_bytes dots', *(sum(r[key] for r in runs) for key in ['bytes', 'kb_bytes', 'dots']))
        print('arm hit gain loss plus minus saved missed changes; candidate W/L/T vs arm')
        for key in runs[0]['arms']:
            rows = [r['arms'][key] for r in runs]
            for row, run in zip(rows, runs, strict=True):
                for reference, up, down in [('own', 'gain', 'loss'), ('two', 'plus', 'minus'),
                                            ('three', 'saved', 'missed')]:
                    if row['hit']-run['arms'][reference]['hit'] != row[up]-row[down]:
                        raise ValueError('inconsistent deltas')
            deltas = [r['arms']['candidate']['hit']-r['arms'][key]['hit'] for r in runs]
            print(key, *(sum(row[k] for row in rows) for k in
                  ['hit', 'gain', 'loss', 'plus', 'minus', 'saved', 'missed', 'changes']),
                  sum(v > 0 for v in deltas), sum(v < 0 for v in deltas), deltas.count(0))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('records', type=Path, nargs='*')
    args = parser.parse_args()
    for path in args.records or sorted(Path(__file__).parent.glob('ke*.json')):
        report(path)
